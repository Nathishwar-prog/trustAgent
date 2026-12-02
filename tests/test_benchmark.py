from pathlib import Path
from benchmarks.experiment_runner import cases, run_case, summarize


def test_case_catalog():
    catalog = cases()
    assert len(catalog) == 30
    assert sum(c["fault"] is None for c in catalog) == 10
    assert len({c["case_id"] for c in catalog}) == 30


def test_comparable_policies(tmp_path):
    case = cases()[0]
    rows = [
        run_case(case, p, tmp_path / p)
        for p in ["scar", "full_restart", "task_level", "multi_agent", "single_agent"]
    ]
    by = {r["policy"]: r for r in rows}
    assert (
        by["scar"]["correct"]
        and by["full_restart"]["correct"]
        and by["task_level"]["correct"]
    )
    assert by["scar"]["recovery_operations"] < by["full_restart"]["recovery_operations"]
    assert not by["multi_agent"]["correct"]
    assert len(summarize(rows)) == 5


def test_completion_is_separate_from_correctness(tmp_path):
    case = cases()[0]
    uncorrected = run_case(case, "multi_agent", tmp_path / "multi")
    assert uncorrected["completion"] and not uncorrected["correct"]
    unverified = run_case(case, "no_revalidation", tmp_path / "ablation")
    assert (
        unverified["correct"]
        and unverified["abstained"]
        and unverified["human_intervention"]
    )
