"""Supervised trusted workers. Resource isolation is not an arbitrary-code sandbox."""

import os
import time
import signal
import multiprocessing as mp
from sqlalchemy import text


def alive(pid) -> bool:
    if not pid:
        return False
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.restype = wintypes.HANDLE
        handle = kernel.OpenProcess(0x1000, False, int(pid))
        if not handle:
            return False
        code = wintypes.DWORD()
        try:
            return (
                bool(
                    kernel.GetExitCodeProcess(
                        wintypes.HANDLE(handle), ctypes.byref(code)
                    )
                )
                and code.value == 259
            )
        finally:
            kernel.CloseHandle(wintypes.HANDLE(handle))
    try:
        from pathlib import Path

        status = Path(f"/proc/{int(pid)}/stat")
        if status.exists() and status.read_text().split(")")[-1].strip().startswith(
            "Z"
        ):
            return False
        os.kill(int(pid), 0)
        return True
    except OSError:
        return False


def _child(settings_values, run_id, action, kwargs):
    # Linux kills the worker if its supervising API process dies.
    if os.name == "posix":
        try:
            import ctypes

            ctypes.CDLL(None).prctl(1, signal.SIGKILL)
        except (AttributeError, OSError):
            pass
        import resource

        memory = int(settings_values["max_worker_memory_mb"]) * 1024**2
        resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
        cpu = int(settings_values["max_execution_seconds"]) + 5
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
    from threadpoolctl import threadpool_limits
    from trustds.config import Settings
    from trustds.services.application import Application

    service = Application(Settings(**settings_values), recover_on_start=False)
    try:
        with threadpool_limits(limits=1):
            if action == "execute":
                service._execute_local(run_id)
            elif action == "repair":
                result = service._repair_local(run_id, **kwargs)
                record = service.registry.get(run_id, "run")
                record["last_recovery"] = result
                service.registry.put("run", record, run_id)
            else:
                raise ValueError("Unsupported worker action")
    finally:
        service.pool.shutdown(wait=False)
        service.registry.engine.dispose()


def supervise(service, run_id: str, action: str, kwargs=None) -> dict:
    """Hard deadline includes startup, all operations, validation and provider calls."""
    import uuid

    token = uuid.uuid4().hex
    deadline = time.time() + service.settings.max_execution_seconds
    registry = service.registry
    with registry.engine.connect() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        prior = (
            conn.execute(text("SELECT * FROM jobs WHERE run_id=:id"), {"id": run_id})
            .mappings()
            .first()
        )
        if (
            prior
            and prior["status"] == "running"
            and prior["deadline"] > time.time()
            and alive(prior["owner_pid"])
        ):
            conn.rollback()
            raise ValueError("Run already has an active worker")
        conn.execute(
            text(
                "INSERT INTO jobs(run_id,token,owner_pid,deadline,status) VALUES (:id,:token,:pid,:deadline,'running') ON CONFLICT(run_id) DO UPDATE SET token=excluded.token,owner_pid=excluded.owner_pid,child_pid=NULL,deadline=excluded.deadline,status=excluded.status"
            ),
            {"id": run_id, "token": token, "pid": os.getpid(), "deadline": deadline},
        )
        conn.commit()
    process = mp.get_context("spawn").Process(
        target=_child,
        args=(service.settings.model_dump(mode="json"), run_id, action, kwargs or {}),
        daemon=True,
    )
    reason = None
    try:
        process.start()
        with registry.engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE jobs SET child_pid=:pid WHERE run_id=:id AND token=:token"
                ),
                {"pid": process.pid, "id": run_id, "token": token},
            )
        while process.is_alive():
            if time.time() >= deadline:
                reason = "hard_timeout"
                break
            if registry.get(run_id, "run").get("cancel_requested"):
                reason = "cancelled"
                break
            process.join(timeout=0.1)
        if reason:
            process.terminate()
            process.join(timeout=2)
            if process.is_alive():
                process.kill()
                process.join(timeout=2)
        elif process.exitcode != 0:
            reason = "worker_failed"
    except BaseException:
        if process.pid and process.is_alive():
            process.terminate()
            process.join(timeout=2)
        reason = "supervisor_failed"
        raise
    finally:
        if reason:
            record = registry.get(run_id, "run")
            record.update(
                status="cancelled" if reason == "cancelled" else "human_review",
                error=reason,
            )
            registry.put("run", record, run_id)
            registry.log(
                run_id,
                "error",
                {
                    "error_type": reason,
                    "message": "Supervised worker stopped; partial artifacts require revalidation",
                    "recovery_status": "human_review",
                },
            )
        with registry.engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE jobs SET status=:status WHERE run_id=:id AND token=:token"
                ),
                {
                    "status": "interrupted" if reason else "done",
                    "id": run_id,
                    "token": token,
                },
            )
    return registry.get(run_id, "run")


def recover_interrupted(service):
    """Resume orphaned jobs at startup, bounded by a persistent restart counter."""
    with service.registry.engine.connect() as conn:
        jobs = {
            r["run_id"]: dict(r)
            for r in conn.execute(text("SELECT * FROM jobs")).mappings()
        }
    for record in service.registry.list("run"):
        if record.get("status") not in ("queued", "running", "recovering"):
            continue
        job = jobs.get(record["id"])
        if (
            job
            and job["status"] == "running"
            and alive(job["owner_pid"])
            and job["deadline"] > time.time()
        ):
            continue
        if job and alive(job["child_pid"]):
            record.update(
                status="human_review",
                error="Previous worker still exists; manual review required",
            )
        elif record.get("restart_attempts", 0) >= service.settings.max_restart_attempts:
            record.update(
                status="human_review", error="Automatic restart budget exhausted"
            )
        else:
            record.update(
                status="queued",
                restart_attempts=record.get("restart_attempts", 0) + 1,
                cancel_requested=False,
            )
            service.registry.put("run", record, record["id"])
            service.pool.submit(service.execute, record["id"])
            continue
        service.registry.put("run", record, record["id"])
