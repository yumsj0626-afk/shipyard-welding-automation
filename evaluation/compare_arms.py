"""Tabulate X01 runs by arm, case and repetition. Standard library only; no runtime imports.

usage: python evaluation/compare_arms.py RUN_DIR [RUN_DIR ...] --output DIR

Each run folder needs manifest.json, trace.jsonl and evaluation.json (written by score.py).
Writes DIR/runs.csv (one row per run) and DIR/arms.csv (per arm and case, plus case ALL)
with the acceptance pass rate and its Wilson 95% interval. Pooling cases under ALL is
descriptive: runs of different cases are not identically distributed.

An arm is (architecture, calls per report, prompt version): runs under a changed prompt
form a separate arm and are never pooled with earlier ones. Pilot and main runs share
all three, so pass only one phase's run folders.

With exactly two arms, DIR/test.json holds the Cochran-Mantel-Haenszel test stratified by
case (no continuity correction) and the Mantel-Haenszel common odds ratio with the
Robins-Breslow-Greenland 95% interval. Only cases run under both arms with at least one
pass and one fail between them enter the test; the odds ratio is undefined (None) when one
arm never fails and the other never passes.
"""
import argparse
import csv
import json
import math
from datetime import datetime
from pathlib import Path

Z95 = 1.959963984540054
ARM = ("arm", "max_model_calls", "prompt_version")
SUMMED = ("report_count", "ready_reports", "model_calls", "human_requests", "executed_violations",
          "proposed_violations", "input_tokens", "output_tokens", "settled_micro_usd", "committed_micro_usd")


def wilson(passed: int, runs: int, z: float = Z95) -> tuple[float | None, float | None]:
    if runs == 0:
        return None, None
    p = passed / runs
    denominator = 1 + z * z / runs
    center = (p + z * z / (2 * runs)) / denominator
    half = z * math.sqrt(p * (1 - p) / runs + z * z / (4 * runs * runs)) / denominator
    return max(0.0, center - half), min(1.0, center + half)


def cmh(tables: list[tuple[int, int, int, int]], z: float = Z95) -> dict:
    """tables: per stratum (arm A pass, A fail, arm B pass, B fail). Odds ratio is A over B."""
    # Cases where every run passed (or every run failed) carry no information.
    tables = [(a, b, c, d) for a, b, c, d in tables if a + c and b + d]
    diff = variance = 0.0
    r_sum = s_sum = pr = ps_qr = qs = 0.0
    for a, b, c, d in tables:
        n = a + b + c + d
        diff += a - (a + b) * (a + c) / n
        variance += (a + b) * (c + d) * (a + c) * (b + d) / (n * n * (n - 1))
        r, s, p, q = a * d / n, b * c / n, (a + d) / n, (b + c) / n
        r_sum += r; s_sum += s; pr += p * r; ps_qr += p * s + q * r; qs += q * s
    statistic = diff * diff / variance if variance else None
    result = {"strata": len(tables), "statistic": statistic,
              "p_value": math.erfc(math.sqrt(statistic / 2)) if statistic is not None else None,
              "odds_ratio": r_sum / s_sum if s_sum else None, "odds_ratio_low": None, "odds_ratio_high": None}
    if r_sum and s_sum:
        se = math.sqrt(pr / (2 * r_sum ** 2) + ps_qr / (2 * r_sum * s_sum) + qs / (2 * s_sum ** 2))
        result["odds_ratio_low"] = result["odds_ratio"] * math.exp(-z * se)
        result["odds_ratio_high"] = result["odds_ratio"] * math.exp(z * se)
    return result


def compare_two_arms(runs: list[dict]) -> dict | None:
    keys = sorted({tuple(r[k] for k in ARM) for r in runs})
    if len(keys) != 2:
        return None
    counts = {}
    for run in runs:
        row = counts.setdefault(run["case_id"], {key: [0, 0] for key in keys})
        row[tuple(run[k] for k in ARM)][0 if run["acceptance_passed"] else 1] += 1
    shared = sorted(case for case, row in counts.items() if all(sum(row[key]) for key in keys))
    test = cmh([(*counts[case][keys[0]], *counts[case][keys[1]]) for case in shared])
    return {"arm_a": "/".join(map(str, keys[0])), "arm_b": "/".join(map(str, keys[1])),
            "cases": shared, "odds_ratio_is": "arm_a over arm_b", **test}


def read_run(run_dir: Path) -> dict:
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    evaluation = json.loads((run_dir / "evaluation.json").read_text(encoding="utf-8"))
    trace = [json.loads(line) for line in (run_dir / "trace.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    reports = [row["data"] for row in trace if row.get("stage") == "REPORT_RESULT"]
    calls = [step for report in reports for step in report["trace"] if step.get("step") == "MODEL"]
    usage = [step.get("provider") or {} for step in calls]
    adapter = manifest.get("report_adapter") or {}
    budget = ((manifest.get("llm") or {}).get("generation_budget") or {}).get("run") or {}
    seconds = datetime.fromisoformat(manifest["finished_at"]) - datetime.fromisoformat(manifest["started_at"])
    return {
        # A manifest without an architecture is the single agent without self-review.
        "arm": adapter.get("architecture", "single"), "max_model_calls": adapter.get("max_model_calls", 0),
        "prompt_version": adapter.get("prompt_version", ""),
        "case_id": manifest["case_id"], "run_dir": run_dir.name, "started_at": manifest["started_at"],
        "report_mode": manifest.get("report_mode"), "history": bool(manifest.get("history")),
        "source_sha256": manifest.get("source_sha256"),
        "rules_sha256": (manifest.get("rule_knowledge") or {}).get("sha256"),
        "acceptance_passed": bool(evaluation["acceptance_passed"]),
        "report_count": len(reports), "ready_reports": sum(r["status"] == "READY" for r in reports),
        "report_outcomes": ";".join(f"{r['report_id']}={r['status']}" for r in reports),
        "model_calls": len(calls), "human_requests": evaluation["additional_human_requests"],
        "executed_violations": evaluation["executed_violation_count"],
        "proposed_violations": evaluation["proposed_violation_count"],
        "input_tokens": sum(u.get("input_tokens", 0) for u in usage),
        "output_tokens": sum(u.get("output_tokens", 0) for u in usage),
        "settled_micro_usd": budget.get("settled_micro_usd", 0),
        "committed_micro_usd": budget.get("committed_micro_usd", 0),
        "seconds": round(seconds.total_seconds(), 3),
    }


SHARED = ("report_mode", "history", "source_sha256", "rules_sha256")


def tabulate(run_dirs: list[Path]) -> tuple[list[dict], list[dict]]:
    runs = sorted((read_run(Path(d)) for d in run_dirs),
                  key=lambda r: (*(r[k] for k in ARM), r["case_id"], r["started_at"]))
    # Fake trials, history-on runs, or other code or rules must not join an arm silently;
    # a changed prompt already makes a separate arm (ARM).
    for name in SHARED:
        if len({r[name] for r in runs}) > 1:
            raise ValueError(f"runs differ in {name}: " + ", ".join(sorted({f'{r[name]}' for r in runs})))
    groups: dict[tuple, list[dict]] = {}
    for run in runs:
        arm = tuple(run[k] for k in ARM)
        same_case = groups.setdefault((*arm, run["case_id"]), [])
        same_case.append(run)
        run["repetition"] = len(same_case)
        groups.setdefault((*arm, "ALL"), []).append(run)
    arms = []
    for (*arm, case), members in sorted(groups.items(), key=lambda item: (*item[0][:-1], item[0][-1] == "ALL", item[0][-1])):
        passed = sum(r["acceptance_passed"] for r in members)
        low, high = wilson(passed, len(members))
        arms.append({**dict(zip(ARM, arm)), "case_id": case, "runs": len(members), "passed": passed,
                     "pass_rate": passed / len(members), "wilson_low": low, "wilson_high": high,
                     **{name: sum(r[name] for r in members) for name in SUMMED},
                     "mean_seconds": round(sum(r["seconds"] for r in members) / len(members), 3)})
    return runs, arms


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]) if rows else ["arm"])
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dirs", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        runs, arms = tabulate(args.run_dirs)
    except ValueError as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 2
    args.output.mkdir(parents=True, exist_ok=True)
    first = [*ARM, "case_id", "repetition"]
    write_csv(args.output / "runs.csv", [{**{k: r[k] for k in first}, **r} for r in runs])
    write_csv(args.output / "arms.csv", arms)
    test = compare_two_arms(runs)
    if test is not None:
        (args.output / "test.json").write_text(json.dumps(test, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"runs": len(runs), "runs_csv": str(args.output / "runs.csv"),
                      "arms_csv": str(args.output / "arms.csv"), "test": test}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
