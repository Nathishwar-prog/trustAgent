import argparse
import json
from pathlib import Path
from trustds.config import Settings
from trustds.services.application import Application
from trustds.schemas import Task
from benchmarks.faults import inject
from scripts.datasets import retail


def demo(root):
    app = Application(Settings(storage_root=Path(root), llm_provider="offline"))
    dataset = app.upload(retail().to_csv(index=False).encode(), "retail.csv")
    run = app.create_run(
        Task(
            dataset_id=dataset,
            task_type="regression",
            target="sales",
            features=["quantity", "unit_price", "region"],
            request="Analyze retail revenue and predict sales",
        )
    )
    state = app.registry.get(run)
    if state["status"] != "verified":
        raise RuntimeError(state)
    before = app.registry.latest(run)
    inject(app, run, "revenue")
    result = app.repair(run)
    assert result["status"] == "verified", result
    after = app.registry.latest(run)
    assert before["customers"]["artifact_id"] == after["customers"]["artifact_id"]
    assert before["model"]["artifact_id"] == after["model"]["artifact_id"]
    assert (
        before["claim:revenue"]["artifact_id"] != after["claim:revenue"]["artifact_id"]
    )
    (Path(root) / "demo-report.md").write_text(app.report(run))
    summary = dict(
        run_id=run,
        status=result["status"],
        affected=result["affected"],
        preserved=result["preserved"],
        recovery_seconds=result["seconds"],
        recovery_operations=result["operations"],
    )
    baseline = app.create_run(
        Task(
            dataset_id=dataset,
            task_type="regression",
            target="sales",
            features=["quantity", "unit_price", "region"],
            request="Baseline comparison",
        )
    )
    inject(app, baseline, "revenue")
    full = app.repair(baseline, policy="full_restart")
    assert full["status"] == "verified"
    summary["full_restart_seconds"] = full["seconds"]
    summary["full_restart_operations"] = full["operations"]
    summary["comparison_limit"] = (
        "One synthetic run; timings are not general performance claims"
    )
    app.pool.shutdown(wait=True)
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="runtime/demo")
    args = parser.parse_args()
    demo(args.root)
