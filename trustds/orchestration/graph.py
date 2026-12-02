import time
import sqlite3
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from trustds.schemas import Step
from trustds.llm.providers import provider
from trustds.orchestration.operations import build_operations
from trustds.contracts.engine import validate
from trustds.scar.engine import recover


class WorkflowState(TypedDict, total=False):
    run_id: str
    dataset_id: str
    stage: str
    plan: dict
    completed: list[str]
    artifacts: dict[str, str]
    failed_contracts: list[dict]
    recovery_attempts: int
    human_review: bool
    tokens: int | None
    requests: int
    elapsed: float
    errors: list[dict]


class Workflow:
    def __init__(self, registry, settings, run_id, df, task):
        self.registry = registry
        self.settings = settings
        self.run_id = run_id
        self.df = df
        self.task = task
        self.operations = build_operations(df, task, settings, run_id)
        self.started = time.monotonic()
        self.count = 0

    def check_budget(self):
        if time.monotonic() - self.started > self.settings.max_execution_seconds:
            raise TimeoutError("Execution time budget exceeded")
        if self.registry.get(self.run_id).get("cancel_requested"):
            raise InterruptedError("Run cancelled")

    def execute(self, name):
        self.check_budget()
        op = self.operations[name]
        latest = self.registry.latest(self.run_id)
        inputs = {n: latest[n] for n in op.inputs}
        if any(a["validation_status"] != "valid" for a in inputs.values()):
            raise ValueError("Unverified input blocked")
        start = time.monotonic()
        self.registry.checkpoint(self.run_id, name, None, "running")
        payload = op.compute(inputs)
        artifact = self.registry.register(
            self.run_id,
            name,
            payload,
            [a["artifact_id"] for a in inputs.values()],
            op.agent,
            parameters=self.task.model_dump(),
            columns=op.columns,
            scope=op.scope,
        )
        self.count += 1
        latest[name] = artifact
        checks = validate(artifact, latest, self.task, self.df)
        good = all(c["status"] in ("PASS", "NOT_APPLICABLE") for c in checks)
        self.registry.status(artifact["artifact_id"], "valid" if good else "invalid")
        for c in checks:
            self.registry.log(self.run_id, "contract", dict(name=name, **c))
        self.registry.log(
            self.run_id,
            "execution",
            dict(
                agent_id=op.agent,
                operation_id=name,
                artifact_id=artifact["artifact_id"],
                seconds=time.monotonic() - start,
                valid=good,
            ),
        )
        self.registry.checkpoint(
            self.run_id,
            name,
            artifact["artifact_id"],
            "verified" if good else "invalid",
        )
        if not good:
            raise ValueError("Mandatory contract failed: " + name)
        return artifact

    def verify_all(self):
        checks = []
        for name in self.operations:
            latest = self.registry.latest(self.run_id)
            if name not in latest:
                continue
            a = latest[name]
            results = validate(a, latest, self.task, self.df)
            good = all(c["status"] in ("PASS", "NOT_APPLICABLE") for c in results)
            self.registry.status(a["artifact_id"], "valid" if good else "invalid")
            for c in results:
                record = dict(name=name, **c)
                checks.append(record)
                self.registry.log(self.run_id, "contract", record)
        return checks

    def run(self, resume=False):
        def planning(state):
            prior = self.registry.logs(self.run_id, "plan")
            if prior and [s["operation"] for s in prior[-1]["steps"]] == list(
                self.operations
            ):
                return dict(
                    plan=prior[-1],
                    stage="execution",
                    tokens=self.registry.get(self.run_id).get("tokens", 0),
                )
            p = provider(self.settings)
            plan = p.plan(
                self.task.request,
                [
                    Step(operation=n, agent=o.agent, inputs=o.inputs)
                    for n, o in self.operations.items()
                ],
            )
            self.registry.log(self.run_id, "plan", plan.model_dump())
            return dict(
                plan=plan.model_dump(),
                stage="execution",
                tokens=p.tokens if p.usage_available else None,
                requests=p.requests,
            )

        def execute(state):
            self.verify_all()  # Never trust a prior validation flag after interruption.
            errors = []
            for name in [step["operation"] for step in state["plan"]["steps"]]:
                current = self.registry.latest(self.run_id)
                if name in current and current[name]["validation_status"] == "valid":
                    continue
                try:
                    self.execute(name)
                except Exception as exc:
                    errors.append(
                        dict(
                            operation=name,
                            type=type(exc).__name__,
                            message=(
                                str(exc)
                                if isinstance(
                                    exc, (ValueError, InterruptedError, TimeoutError)
                                )
                                else "Operation failed"
                            ),
                        )
                    )
                    break
            return dict(
                stage="verification",
                errors=errors,
                completed=list(self.registry.latest(self.run_id)),
                artifacts={
                    n: a["artifact_id"]
                    for n, a in self.registry.latest(self.run_id).items()
                },
            )

        def verify(state):
            checks = self.verify_all()
            failed = [
                c for c in checks if c["status"] not in ("PASS", "NOT_APPLICABLE")
            ]
            return dict(
                failed_contracts=failed, stage="recovery" if failed else "finished"
            )

        def repair(state):
            result = recover(self)
            return dict(
                recovery_attempts=result["attempts"],
                human_review=result["status"] != "verified",
                stage="finished",
            )

        graph = StateGraph(WorkflowState)
        graph.add_node("plan", planning)
        graph.add_node("execute", execute)
        graph.add_node("verify", verify)
        graph.add_node("recover", repair)
        graph.set_entry_point("plan")
        graph.add_edge("plan", "execute")
        graph.add_edge("execute", "verify")
        graph.add_conditional_edges(
            "verify", lambda s: "recover" if s["failed_contracts"] else END
        )
        graph.add_edge("recover", END)
        with SqliteSaver.from_conn_string(
            str(self.settings.storage_root / "checkpoints.db")
        ) as saver:
            app = graph.compile(checkpointer=saver)
            result = app.invoke(
                dict(
                    run_id=self.run_id,
                    dataset_id=self.task.dataset_id,
                    stage="planning",
                    errors=[],
                    human_review=False,
                ),
                config={
                    "configurable": {"thread_id": self.run_id},
                    "recursion_limit": 12,
                },
            )
        latest = self.registry.latest(self.run_id)
        valid = (
            len(latest) == len(self.operations)
            and all(a["validation_status"] == "valid" for a in latest.values())
            and not result.get("errors")
        )
        result.update(
            status="verified" if valid else "human_review",
            elapsed=time.monotonic() - self.started,
            operations=self.count,
        )
        return result
