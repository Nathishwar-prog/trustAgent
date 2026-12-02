"""SCAR: contract-driven impact analysis and topological selective execution."""

import time
import networkx as nx

STRATEGIES = {
    "data_engineer": "reapply_transformation",
    "statistical_analyst": "recalculate_statistic",
    "ml_engineer": "refit_or_recalculate",
    "visualization": "regenerate_chart",
    "explainability": "regenerate_explanation",
    "reporter": "regenerate_claims",
}


def operation_graph(operations):
    g = nx.DiGraph()
    for name, op in operations.items():
        g.add_node(name)
        for parent in op.inputs:
            g.add_edge(parent, name)
    if not nx.is_directed_acyclic_graph(g):
        raise ValueError("Producer graph contains a cycle")
    return g


def affected_set(graph, failed, operations, granular=True):
    affected = set(failed)
    for n in failed:
        affected.update(nx.descendants(graph, n))
    if not granular or any(operations[n].scope == "unknown" for n in affected):
        return set(graph)
    return affected


def recover(
    workflow, policy="scar", granular=True, revalidate=True, claim_invalidation=True
):
    start = time.monotonic()
    r = workflow.registry
    run = workflow.run_id
    initial = workflow.verify_all()
    failed = {
        c["name"] for c in initial if c["status"] not in ("PASS", "NOT_APPLICABLE")
    }
    if not failed:
        return dict(
            status="no_failure",
            affected=[],
            preserved=list(workflow.operations),
            attempts=0,
            seconds=0.0,
            operations=0,
        )
    g = operation_graph(workflow.operations)
    affected = affected_set(g, failed, workflow.operations, granular)
    if policy == "full_restart":
        affected = set(g)
    elif policy == "task_level":
        agents = {workflow.operations[n].agent for n in affected}
        affected = {n for n, op in workflow.operations.items() if op.agent in agents}
        for n in list(affected):
            affected.update(nx.descendants(g, n))
    before = r.latest(run)
    preserved = set(g) - affected
    for n in affected:
        if n in before:
            r.status(before[n]["artifact_id"], "invalid" if n in failed else "stale")
    attempts = 0
    executed = []
    outcome = "human_review"
    for attempt in range(workflow.settings.max_recovery_attempts):
        attempts = attempt + 1
        for name in nx.topological_sort(g):
            if name not in affected:
                continue
            if not claim_invalidation and name.startswith(("claim:", "report")):
                continue
            try:
                workflow.check_budget()
                workflow.execute(name)
                executed.append(name)
            except Exception as e:
                r.log(
                    run,
                    "error",
                    dict(
                        operation_id=name,
                        error_type=type(e).__name__,
                        message="Recovery operation failed",
                        recovery_status="human_review",
                    ),
                )
                break
        checks = workflow.verify_all() if revalidate else []
        if (
            revalidate
            and len(r.latest(run)) == len(workflow.operations)
            and all(c["status"] in ("PASS", "NOT_APPLICABLE") for c in checks)
        ):
            outcome = "verified"
            break
        if not revalidate:
            outcome = "unverified"
            break
    after = r.latest(run)
    if outcome == "verified":
        for name in preserved:
            if (
                before[name]["artifact_id"] != after[name]["artifact_id"]
                or after[name]["validation_status"] != "valid"
            ):
                raise ValueError("Invalid preservation")
    result = dict(
        status=outcome,
        failed=sorted(failed),
        affected=sorted(affected),
        preserved=sorted(preserved),
        attempts=attempts,
        seconds=time.monotonic() - start,
        operations=len(executed),
        executed=executed,
        replacements={
            n: {
                "before": before[n]["artifact_id"],
                "after": after[n]["artifact_id"],
                "strategy": STRATEGIES[workflow.operations[n].agent],
            }
            for n in affected
            if n in before and n in after
        },
        evidence=[c for c in initial if c["status"] not in ("PASS", "NOT_APPLICABLE")],
        tokens=0,
        policy=policy,
    )
    r.log(run, "recovery", result)
    return result
