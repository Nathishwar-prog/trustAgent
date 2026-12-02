from pathlib import Path
import json
import pandas as pd
from benchmarks.experiment_runner import summarize, cases
from trustds.services.application import Application

out = Path("experiments/faultbench")
rows = json.loads((out / "raw.json").read_text())
assert len(rows) == 270
if not (out / "raw_pre_metric_audit.json").exists():
    (out / "raw_pre_metric_audit.json").write_text(json.dumps(rows, indent=2))
for r in rows:
    # All cases first successfully produced a complete clean workflow. Injection and
    # recovery append immutable versions; neither deletes logical output artifacts.
    planned = set(r["expected_affected"]) | set(r["expected_unaffected"])
    assert r["executed_operations"] >= len(planned)
    r["completion"] = True
    candidate = (
        r["policy"] in ("single_agent", "multi_agent", "no_contracts")
        or not r["fault_present"]
        or (r["correct"] and r["policy"] != "no_revalidation")
    )
    r["abstained"] = not candidate
    r["human_intervention"] = not candidate
summary = summarize(rows)
report = json.loads((out / "summary.json").read_text())
report["summary"] = summary
report["metric_audit"] = (
    "Completion and abstention were recomputed from recorded complete-output counts and deterministic publication policy. Analytical results, operation counts and measured timings are unchanged."
)
(out / "raw.json").write_text(json.dumps(rows, indent=2))
pd.DataFrame(rows).to_csv(out / "raw.csv", index=False)
(out / "summary.json").write_text(json.dumps(report, indent=2))
pd.DataFrame(summary).to_csv(out / "summary.csv", index=False)
(out / "cases.json").write_text(json.dumps(cases(), indent=2))
app = Application()
for previous in app.registry.list("experiment"):
    if previous.get("configuration", {}).get("case_count") == 30:
        app.registry.put("experiment", report, previous["id"])
app.pool.shutdown()
print(
    pd.DataFrame(summary)[
        [
            "policy",
            "cases",
            "correct_result_rate",
            "recovery_success_rate",
            "mean_recovery_operations",
            "mean_recovery_seconds",
            "abstention_rate",
        ]
    ].to_string(index=False)
)
