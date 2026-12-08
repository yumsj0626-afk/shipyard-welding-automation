"""X01 arms on fake scripts: single + self-review (B3) and split roles (C) reach the same scorer."""
import csv
import json
import math
from pathlib import Path

import pytest

from evaluation import compare_arms
from evaluation.score import score_run
from shipyard import cli

ROOT = Path(__file__).resolve().parents[1]
LOAD_RECORDS = cli.load_report_records


CASES = ("D01", "D02", "D03", "D04", "V1", "V2", "V3", "V6")
# The CLI turns the case files' single scripts into split steps itself (split_fake_script).
SCRIPTS = {"single": lambda single: [*single, single[1]],  # self-review confirms the proposal
           "split": lambda single: single}


def run_arm(monkeypatch, tmp_path, case, arch):
    def scripted(path, **kwargs):
        records = LOAD_RECORDS(path, **kwargs)
        for record in records.values():
            record.responses = SCRIPTS[arch](record.responses)
        return records

    monkeypatch.setattr(cli, "load_report_records", scripted)
    output = tmp_path / f"{case}-{arch}"
    summary = cli.run_case(case, output, ROOT, report_mode="fake", agent_arch=arch, max_model_calls=3)
    answers = ROOT / "evaluation/dev" / case
    evaluation = score_run(output, answers / "oracle.json", answers / "truth.jsonl")
    (output / "evaluation.json").write_text(json.dumps(evaluation), encoding="utf-8")
    return output, summary, evaluation


def test_d01_and_v6_pass_the_independent_scorer_under_both_arms(monkeypatch, tmp_path):
    runs = []
    for case in ("D01", "V6"):
        for arch in ("single", "split"):
            output, summary, evaluation = run_arm(monkeypatch, tmp_path, case, arch)
            assert evaluation["acceptance_passed"], evaluation["issues"]
            assert summary["reports"]["model_calls"] == 3 * summary["reports"]["count"]
            adapter = json.loads((output / "manifest.json").read_text())["report_adapter"]
            assert adapter["architecture"] == arch and adapter["max_model_calls"] == 3
            assert json.loads((output / "manifest.json").read_text())["command"].endswith(f"--agent-arch {arch}")
            runs.append(output)

    assert compare_arms.main([*map(str, runs), "--output", str(tmp_path / "table")]) == 0
    with (tmp_path / "table/runs.csv").open(newline="") as source:
        rows = list(csv.DictReader(source))
    assert {(r["arm"], r["case_id"], r["repetition"], r["acceptance_passed"]) for r in rows} == {
        (arch, case, "1", "True") for arch in ("single", "split") for case in ("D01", "V6")}
    with (tmp_path / "table/arms.csv").open(newline="") as source:
        overall = {r["arm"]: r for r in csv.DictReader(source) if r["case_id"] == "ALL"}
    assert {arm: (row["runs"], row["passed"], row["model_calls"]) for arm, row in overall.items()} == {
        "single": ("2", "2", "18"), "split": ("2", "2", "18")}
    assert float(overall["split"]["wilson_low"]) == pytest.approx(0.3424, abs=1e-4)
    test = json.loads((tmp_path / "table/test.json").read_text())
    assert test["cases"] == ["D01", "V6"] and test["p_value"] is None  # all passed: nothing to test

    # A run under other conditions (here: a responses run) must not join the fake runs' arms.
    manifest_path = runs[0] / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest_path.write_text(json.dumps({**manifest, "report_mode": "responses"}))
    assert compare_arms.main([*map(str, runs), "--output", str(tmp_path / "mixed")]) == 2
    assert not (tmp_path / "mixed").exists()


@pytest.mark.parametrize("arch", ["single", "split"])
@pytest.mark.parametrize("case", CASES)
def test_every_registered_case_passes_the_scorer_under_both_arms(monkeypatch, tmp_path, case, arch):
    _, summary, evaluation = run_arm(monkeypatch, tmp_path, case, arch)
    assert evaluation["acceptance_passed"], evaluation["issues"]
    assert summary["reports"]["model_calls"] == 3 * summary["reports"]["count"]


def test_cli_fake_split_replays_the_case_scripts_without_test_help(tmp_path):
    assert cli.main(["run", "--case", "D01", "--output", str(tmp_path / "run"),
                     "--report-mode", "fake", "--agent-arch", "split"]) == 0
    answers = ROOT / "evaluation/dev/D01"
    assert score_run(tmp_path / "run", answers / "oracle.json", answers / "truth.jsonl")["acceptance_passed"]


def test_wilson_interval_matches_known_values():
    assert compare_arms.wilson(0, 0) == (None, None)
    assert compare_arms.wilson(3, 3) == pytest.approx((0.4385, 1.0), abs=1e-4)
    assert compare_arms.wilson(0, 3) == pytest.approx((0.0, 0.5615), abs=1e-4)
    assert compare_arms.wilson(12, 24) == pytest.approx((0.3143, 0.6857), abs=1e-4)


def test_cmh_reduces_to_known_single_table_values_and_skips_uninformative_cases():
    a, b, c, d = 20, 10, 12, 18
    n = a + b + c + d
    pearson = n * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))
    one = compare_arms.cmh([(a, b, c, d)])
    assert one["statistic"] == pytest.approx(pearson * (n - 1) / n)
    assert one["odds_ratio"] == pytest.approx(a * d / (b * c))
    woolf = (1 / a + 1 / b + 1 / c + 1 / d) ** 0.5  # RBG reduces to Woolf for one table
    assert one["odds_ratio_low"] == pytest.approx(a * d / (b * c) * math.exp(-compare_arms.Z95 * woolf))
    assert one["p_value"] == pytest.approx(0.0401, abs=1e-4)  # chi2(1) = 4.214
    with_ceiling = compare_arms.cmh([(a, b, c, d), (30, 0, 30, 0), (0, 30, 0, 30)])
    assert with_ceiling["strata"] == 1 and with_ceiling["statistic"] == pytest.approx(one["statistic"])
    assert compare_arms.cmh([(30, 0, 30, 0)])["p_value"] is None
    separated = compare_arms.cmh([(30, 0, 0, 30)])
    assert separated["p_value"] < 1e-6 and separated["odds_ratio"] is None


def test_a_changed_prompt_is_a_separate_arm_and_blocks_the_two_arm_test():
    def run(arm, version, passed):
        return {"arm": arm, "max_model_calls": 3, "prompt_version": version, "case_id": "D01",
                "acceptance_passed": passed}
    runs = [run("single", "report-v3+review-v1", True), run("split", "split-v1", False)]
    assert compare_arms.compare_two_arms(runs)["arm_b"] == "split/3/split-v1"
    assert compare_arms.compare_two_arms([*runs, run("split", "split-v2", True)]) is None


def test_arm_options_are_checked_before_any_output_exists(tmp_path):
    assert cli.main(["run", "--case", "D01", "--output", str(tmp_path / "a"), "--agent-arch", "split"]) == 2
    assert cli.main(["run", "--case", "D01", "--output", str(tmp_path / "b"), "--report-mode", "fake",
                     "--llm-ledger", str(tmp_path / "x01.sqlite3")]) == 2
    with pytest.raises(ValueError, match="exactly 3"):
        cli.run_case("D01", tmp_path / "c", ROOT, report_mode="fake", agent_arch="split", max_model_calls=2)
    assert not any(tmp_path.iterdir())
