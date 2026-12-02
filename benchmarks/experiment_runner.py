"""FaultBench evaluator; labels stay here, never enter the recovery engine."""

import argparse
import json
import time
from pathlib import Path
from statistics import mean, stdev
import tempfile
import networkx as nx
import pandas as pd
from scipy.stats import t
from trustds.config import Settings
from trustds.schemas import Task, Step
from trustds.llm.providers import provider
from trustds.services.application import Application
from trustds.scar.engine import operation_graph
from benchmarks.faults import FAULTS, inject
from scripts.datasets import retail

POLICIES = ["single_agent", "multi_agent", "full_restart", "task_level", "scar"]


def cases():
    return [
        dict(
            case_id=f"{fault}-{seed}",
            fault=fault,
            seed=seed,
            split="development" if seed == 11 else "held_out",
            category={
                "revenue": "statistical",
                "denominator": "statistical",
                "chart": "visualization",
                "claim": "report",
                "leakage": "leakage",
                "metric": "evaluation",
                "missing": "data_quality",
                "alignment": "preprocessing",
                "target_leakage": "leakage",
                "explanation": "explainability",
            }[fault],
        )
        for seed in (11, 29)
        for fault in FAULTS
    ] + [
        dict(
            case_id=f"clean-{seed}",
            fault=None,
            seed=seed,
            split="clean_control",
            category="clean",
        )
        for seed in range(100, 110)
    ]


def semantic(payload):
    if isinstance(payload, dict):
        return {
            k: semantic(v)
            for k, v in payload.items()
            if k
            not in {"source", "source_version", "model_id", "file", "sha256", "claims"}
        }
    if isinstance(payload, list):
        return [semantic(v) for v in payload]
    return payload


def run_case(case, policy, root, provider_config=None):
    started = time.perf_counter()
    settings = Settings(
        storage_root=root,
        isolated_workers=False,
        **(provider_config or {"llm_provider": "offline"}),
    )
    app = Application(settings)
    df = retail(case["seed"], 60)
    dataset = app.upload(df.to_csv(index=False).encode(), "retail.csv")
    supervised = case["fault"] in ("leakage", "metric", "target_leakage", "explanation")
    task = Task(
        dataset_id=dataset,
        task_type="regression" if supervised else "descriptive",
        target="sales" if supervised else None,
        features=["quantity", "unit_price", "region"] if supervised else None,
        seed=case["seed"],
    )
    # Single role baseline uses the same fixed tool plan but a sequential controller.
    if policy == "single_agent":
        run = app.registry.put("run", dict(task=task.model_dump(), status="running"))
        workflow = app.workflow(run)
        planner = provider(settings)
        plan = planner.plan(
            task.request,
            [
                Step(operation=n, agent=o.agent, inputs=o.inputs)
                for n, o in workflow.operations.items()
            ],
        )
        app.registry.log(run, "plan", plan.model_dump())
        for step in plan.steps:
            workflow.execute(step.operation)
        record = app.registry.get(run)
        record["status"] = "verified"
        record["tokens"] = planner.tokens if planner.usage_available else None
        record["requests"] = planner.requests
        app.registry.put("run", record, run)
    else:
        run = app.create_run(task)
    if app.registry.get(run)["status"] != "verified":
        raise RuntimeError("Clean baseline failed: " + str(app.registry.get(run)))
    clean = app.registry.latest(run)
    graph = operation_graph(app.workflow(run).operations)
    location = inject(app, run, case["fault"]) if case["fault"] else None
    expected_affected = (
        ({location} | nx.descendants(graph, location)) if location else set()
    )
    before = app.registry.latest(run)
    detection = []
    recovery = dict(
        seconds=0.0,
        operations=0,
        affected=[],
        preserved=list(clean),
        status="no_recovery",
    )
    if policy not in ("single_agent", "multi_agent", "no_contracts"):
        detection = app.workflow(run).verify_all()
        if case["fault"]:
            recovery = app.repair(
                run,
                policy if policy in ("full_restart", "task_level") else "scar",
                granular=policy != "no_lineage",
                revalidate=policy != "no_revalidation",
                claim_invalidation=policy != "no_claim_invalidation",
            )
    detected = {
        c["name"] for c in detection if c["status"] not in ("PASS", "NOT_APPLICABLE")
    }
    # Evaluation happens after execution. No truth or oracle checks drive repairs.
    after = app.registry.latest(run)
    oracle_checks = app.workflow(run).verify_all()
    errors = {
        c["name"]
        for c in oracle_checks
        if c["status"] not in ("PASS", "NOT_APPLICABLE")
    }
    numerical_correct = all(
        semantic(a["payload"]) == semantic(clean[n]["payload"])
        for n, a in after.items()
    )
    all_correct = numerical_correct and not errors
    changed = {n for n in before if before[n]["artifact_id"] != after[n]["artifact_id"]}
    independent = set(clean) - expected_affected
    preserved = independent - changed
    claims = [n for n in after if n.startswith("claim:")]
    claim_correct = sum(
        n not in errors
        and semantic(after[n]["payload"]) == semantic(clean[n]["payload"])
        for n in claims
    ) / max(1, len(claims))
    # No-recovery baselines expose candidate outputs to the evaluator only, never the product report endpoint.
    publishes_candidate = (
        policy in ("single_agent", "multi_agent", "no_contracts")
        or recovery["status"] == "verified"
        or location is None
    )
    row = dict(
        **case,
        policy=policy,
        fault_present=bool(case["fault"]),
        detected=bool(detected),
        localized=location in detected if location else None,
        correct=all_correct,
        completion=set(after) == set(clean),
        recovery_success=all_correct if location else None,
        preservation_accuracy=len(preserved) / max(1, len(independent)),
        unnecessary_reexecution=len(changed - expected_affected) / max(1, len(changed)),
        stale_publication=int(publishes_candidate and bool(errors)),
        claim_correctness=claim_correct,
        abstained=not publishes_candidate,
        human_intervention=not publishes_candidate,
        total_seconds=time.perf_counter() - started,
        recovery_seconds=recovery["seconds"],
        recovery_operations=recovery["operations"],
        executed_operations=len(app.registry.logs(run, "execution")),
        tokens=app.registry.get(run).get("tokens", 0),
        requests=app.registry.get(run).get("requests", 0),
        token_mode=settings.llm_provider,
        ground_truth_location=location,
        expected_affected=sorted(expected_affected),
        expected_unaffected=sorted(independent),
        observed_changed=sorted(changed),
        expected_result=semantic(clean[location]["payload"]) if location else None,
    )
    app.pool.shutdown(wait=True)
    app.registry.engine.dispose()
    return row


def summarize(rows):
    result = []
    for policy in sorted({r["policy"] for r in rows}):
        group = [r for r in rows if r["policy"] == policy]
        faults = [r for r in group if r["fault_present"]]
        tp = sum(r["detected"] and r["fault_present"] for r in group)
        fp = sum(r["detected"] and not r["fault_present"] for r in group)
        fn = sum(not r["detected"] and r["fault_present"] for r in group)
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None
        times = [r["recovery_seconds"] for r in faults]
        avg = mean(times) if times else 0
        half = (
            float(t.ppf(0.975, len(times) - 1) * stdev(times) / len(times) ** 0.5)
            if len(times) > 1
            else None
        )
        result.append(
            dict(
                policy=policy,
                cases=len(group),
                faults=len(faults),
                precision=precision,
                recall=recall,
                f1=f1,
                localization_accuracy=(
                    mean(r["localized"] for r in faults) if faults else None
                ),
                recovery_success_rate=(
                    mean(r["recovery_success"] for r in faults) if faults else None
                ),
                correct_result_rate=mean(r["correct"] for r in group),
                task_completion_rate=mean(r["completion"] for r in group),
                preservation_accuracy=mean(r["preservation_accuracy"] for r in group),
                unnecessary_reexecution_rate=mean(
                    r["unnecessary_reexecution"] for r in group
                ),
                stale_publication_rate=mean(r["stale_publication"] for r in group),
                claim_correctness=mean(r["claim_correctness"] for r in group),
                abstention_rate=mean(r["abstained"] for r in group),
                human_intervention_rate=mean(r["human_intervention"] for r in group),
                mean_total_seconds=mean(r["total_seconds"] for r in group),
                mean_recovery_seconds=avg,
                recovery_seconds_ci95=(
                    [max(0, avg - half), avg + half] if half is not None else None
                ),
                mean_executed_operations=mean(r["executed_operations"] for r in group),
                mean_recovery_operations=(
                    mean(r["recovery_operations"] for r in faults) if faults else 0
                ),
                tokens=(
                    sum(r["tokens"] for r in group)
                    if all(r["tokens"] is not None for r in group)
                    else None
                ),
                requests=sum(r.get("requests", 0) for r in group),
            )
        )
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="experiments/faultbench")
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--ablations", action="store_true")
    parser.add_argument(
        "--provider",
        choices=["offline", "compatible", "openai", "groq", "ollama"],
        default="offline",
    )
    parser.add_argument(
        "--allow-paid",
        action="store_true",
        help="Explicitly authorize configured external requests",
    )
    parser.add_argument("--max-total-requests", type=int, default=0)
    args = parser.parse_args()
    if args.provider != "offline" and (
        not args.allow_paid or args.max_total_requests < 1
    ):
        parser.error(
            "External benchmarks require --allow-paid and a positive --max-total-requests"
        )
    requests_used = 0
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    selected = (
        cases() if not args.quick else [cases()[0], cases()[2], cases()[3], cases()[-1]]
    )
    policies = POLICIES + (
        ["no_contracts", "no_lineage", "no_claim_invalidation", "no_revalidation"]
        if args.ablations
        else []
    )
    rows = []
    for case in selected:
        for policy in policies:
            with tempfile.TemporaryDirectory(prefix="trustds-bench-") as tmp:
                if (
                    args.provider != "offline"
                    and requests_used >= args.max_total_requests
                ):
                    raise RuntimeError(
                        "Total provider request budget exhausted; completed raw records retained"
                    )
                config = {"llm_provider": args.provider}
                if args.provider != "offline":
                    config["max_llm_requests_per_run"] = min(
                        3, args.max_total_requests - requests_used
                    )
                row = run_case(case, policy, Path(tmp), config)
                requests_used += row.get("requests", 0)
                rows.append(row)
            print(
                case["case_id"],
                policy,
                "correct=",
                row["correct"],
                "operations=",
                row["recovery_operations"],
                flush=True,
            )
            (out / "raw.json").write_text(json.dumps(rows, indent=2))
    summary = summarize(rows)
    pd.DataFrame(rows).to_csv(out / "raw.csv", index=False)
    pd.DataFrame(summary).to_csv(out / "summary.csv", index=False)
    report = dict(
        configuration={
            "mode": args.provider,
            "total_provider_requests": requests_used,
            "case_count": len(selected),
            "policies": policies,
            "seeds": sorted({c["seed"] for c in selected}),
            "repeats_per_fault": 2 if not args.quick else 1,
        },
        summary=summary,
        limitations=[
            "Synthetic injected faults; not representative prevalence.",
            "Offline single-role and multi-role controllers use identical deterministic tools; these are not live LLM performance comparisons.",
            "Held-out seeds are separate, fault families are shared with development.",
            "Latency confidence intervals pool heterogeneous faults and are descriptive only.",
            "No causal or general novelty claims.",
        ],
    )
    (out / "summary.json").write_text(json.dumps(report, indent=2))
    Application().registry.put("experiment", report)


if __name__ == "__main__":
    main()
