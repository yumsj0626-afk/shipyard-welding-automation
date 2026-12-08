"""X05 auxiliary experiment: due-date dispatching (EDD, ATC) vs the CP-SAT scheduler.

Static t=0 snapshot of D01. The running job (W18) stays fixed; every other job gets
seeded duration/due/weight from a "tight" and a "mild" range. All three plans use the
same constraints (build_constraints) and are checked by the operational checker.
No LLM, database, simulator or upload. See docs/x05-edd.md.

    PYTHONPATH=src python evaluation/edd_compare.py --output outputs/x05-edd
"""
from __future__ import annotations

import argparse
import csv
import math
import random
import sys
import time
from pathlib import Path
from statistics import mean

from shipyard import scheduler
from shipyard.checker import check_plan
from shipyard.cli import load_public_case
from shipyard.constraints import build_constraints
from shipyard.contracts import Assignment, Plan, Policy, SolverResult, new_id

ROOT = Path(__file__).resolve().parents[1]
# (duration ticks, due tick) ranges; weight is always 1-3. Synthetic, not field data.
RANGES = {"tight": ((2, 6), (3, 14)), "mild": ((2, 4), (4, 18))}
SEEDS = range(1, 101)
ORIGINAL_CASES = ("D01", "D02", "D03", "D04")
ATC_K = 2.0  # common textbook look-ahead value; not tuned on these instances
METHODS = ("CPSAT", "EDD", "ATC")


def make_instance(seed: int, range_name: str):
    (dlo, dhi), (ulo, uhi) = RANGES[range_name]
    rng = random.Random(seed)
    snapshot = load_public_case(ROOT, "D01", f"x05-{range_name}-{seed}")
    for job in snapshot.jobs:
        if job.lifecycle == "NOT_STARTED":
            job.duration_ticks = rng.randint(dlo, dhi)
            job.due_tick = rng.randint(ulo, uhi)
            job.weight = rng.randint(1, 3)
    return snapshot


def edd(job, t, lead, pbar):
    return (job.due_tick, -job.weight, job.job_id)


def atc(job, t, lead, pbar):
    """Apparent Tardiness Cost: weight/processing, discounted by slack."""
    lead = max(lead, 1)
    slack = max(job.due_tick - lead - t, 0)
    return (-(job.weight / lead) * math.exp(-slack / (ATC_K * pbar)), job.job_id)


def dispatch(snapshot, constraints, policy, rule) -> Plan:
    """List scheduling: the earliest-free robot takes the best released job by `rule`.

    Released = allowed for the robot and all predecessors end by now. Jobs whose zone is
    free now go first; this keeps DEC-04's no-unjustified-idle rule that the checker
    enforces. Only if none is free does the robot move and wait for a busy zone.
    """
    started = time.perf_counter()
    jobs = {j.job_id: j for j in snapshot.jobs}
    travel = {(t.from_zone_id, t.to_zone_id): t.duration_ticks for t in constraints.travel_setup}
    allowed = constraints.allowed_assignments
    now = snapshot.now_tick
    robot_free = {r.robot_id: now for r in snapshot.robots}
    location = {r.robot_id: r.location_zone_id for r in snapshot.robots}
    zone_free = {z.zone_id: now for z in snapshot.zones}
    end = {j.job_id: j.actual_weld_end for j in snapshot.jobs if j.lifecycle == "COMPLETED"}
    for f in constraints.fixed_executions:
        robot_free[f.robot_id] = max(robot_free[f.robot_id], f.end_tick)
        if f.zone_id is not None:
            zone_free[f.zone_id] = max(zone_free[f.zone_id], f.end_tick)
            location[f.robot_id] = f.zone_id
        if f.phase == "WELD":
            end[f.job_id] = f.end_tick
    pending = [j for j in constraints.required_job_ids if j not in end]
    if any(jobs[j].lifecycle != "NOT_STARTED" for j in pending):
        # shortcut: static snapshots only (no CONTINUATION assignments); add them before replanning mid-run.
        raise ValueError("dispatch supports only NOT_STARTED pending jobs")
    assignments = []
    while pending and robot_free:
        rid = min(robot_free, key=lambda r: (robot_free[r], r))
        t = robot_free[rid]
        ready = [j for j in pending if rid in allowed.get(j, [])
                 and all(end.get(p, math.inf) <= t for p in jobs[j].predecessor_ids)]
        if not ready:
            # Wait for the next predecessor end or the other robots' next decision.
            later = [x for x in end.values() if x > t] + [x for r, x in robot_free.items() if r != rid]
            if later:
                robot_free[rid] = max(t + 1, min(later))
            else:
                del robot_free[rid]  # nothing left this robot can ever do
            continue
        pbar = mean(jobs[j].setup_ticks + jobs[j].duration_ticks for j in pending)
        lead = {j: travel[location[rid], jobs[j].zone_id] + jobs[j].setup_ticks + jobs[j].duration_ticks
                for j in ready}
        zone_ready = [j for j in ready if zone_free[jobs[j].zone_id] <= t]
        job = jobs[min(zone_ready or ready, key=lambda j: rule(jobs[j], t, lead[j], pbar))]
        move_end = t + travel[location[rid], job.zone_id]
        setup_start = max(move_end, zone_free[job.zone_id])
        weld_start = setup_start + job.setup_ticks
        weld_end = weld_start + job.duration_ticks
        assignments.append(Assignment(
            mode="NEW", attempt_id=new_id("attempt"), resume_phase="MOVE", job_id=job.job_id,
            robot_id=rid, zone_id=job.zone_id, move_start=t, move_end=move_end,
            setup_start=setup_start, setup_end=weld_start, weld_start=weld_start, weld_end=weld_end,
            predecessor_ids=job.predecessor_ids, source_position=location[rid]))
        location[rid] = job.zone_id
        robot_free[rid] = zone_free[job.zone_id] = end[job.job_id] = weld_end
        pending.remove(job.job_id)
    return Plan(
        run_id=snapshot.run_id, plan_id=new_id("plan"),
        based_on_state_version=snapshot.state_version, based_on_tick=now,
        based_on_active_plan_version=snapshot.active_plan_version,
        policy_version=policy.policy_version, rule_version=policy.rule_version,
        constraint_hash=constraints.constraint_hash, required_job_ids=constraints.required_job_ids,
        deferred_jobs=constraints.deferred_jobs, fixed_segments=constraints.fixed_executions,
        assignments=assignments,
        solver_result=SolverResult(
            status="FEASIBLE_NOT_PROVEN", elapsed_ms=(time.perf_counter() - started) * 1000,
            reason_codes=[f"DISPATCH_{rule.__name__.upper()}"], termination_reason="HEURISTIC"),
    ).seal()


def metrics(snapshot, constraints, plan) -> dict:
    """Same definitions as the solver's first two objectives, plus makespan and idle ticks."""
    jobs = {j.job_id: j for j in snapshot.jobs}
    now = snapshot.now_tick
    end = {f.job_id: f.end_tick for f in plan.fixed_segments if f.phase == "WELD"}
    end.update({a.job_id: a.weld_end for a in plan.assignments})
    makespan = max(end.values(), default=now)
    busy = {r.robot_id: 0 for r in snapshot.robots}
    for f in plan.fixed_segments:
        busy[f.robot_id] += f.end_tick - max(f.start_tick, now)
    for a in plan.assignments:  # NEW only: move + setup + weld; waiting for a zone counts as idle
        busy[a.robot_id] += a.weld_end - a.move_start - (a.setup_start - a.move_end)
    baseline = {a.job_id: a.robot_id for a in snapshot.baseline_plan.assignments} if snapshot.baseline_plan else {}
    changes = sum(1 for a in plan.assignments if a.mode == "NEW" and a.job_id in baseline
                  and baseline[a.job_id] != a.robot_id
                  and baseline[a.job_id] in constraints.allowed_assignments.get(a.job_id, []))
    return dict(
        weighted_tardiness=sum(jobs[j].weight * max(0, end[j] - jobs[j].due_tick)
                               for j in plan.required_job_ids if j in end),
        makespan=makespan, robot_changes=changes,
        **{f"idle_{r}": makespan - now - b for r, b in sorted(busy.items())})


def compare(snapshot, policy) -> list[dict]:
    constraints = build_constraints(snapshot, policy)
    plans = {"CPSAT": scheduler.solve(snapshot, constraints, policy),
             "EDD": dispatch(snapshot, constraints, policy, edd),
             "ATC": dispatch(snapshot, constraints, policy, atc)}
    rows = []
    for method, plan in plans.items():
        check = check_plan(snapshot, plan, policy)
        rows.append(dict(method=method, status=plan.solver_result.status, checker_passed=check.passed,
                         violations=";".join(check.violations), **metrics(snapshot, constraints, plan),
                         solve_ms=round(plan.solver_result.elapsed_ms, 3)))
    return rows


def run(seeds=SEEDS, ranges=tuple(RANGES), cases=ORIGINAL_CASES) -> list[dict]:
    policy = Policy()
    rows = []
    for case in cases:
        rows += [dict(range="original", case=case, seed="", **r)
                 for r in compare(load_public_case(ROOT, case, f"x05-{case}"), policy)]
    for name in ranges:
        for seed in seeds:
            rows += [dict(range=name, case="D01", seed=seed, **r) for r in compare(make_instance(seed, name), policy)]
    return rows


def _wtl(ours, theirs):
    """Wins/ties/losses for `ours` where smaller is better."""
    pairs = list(zip(ours, theirs))
    return f"{sum(a < b for a, b in pairs)}/{sum(a == b for a, b in pairs)}/{sum(a > b for a, b in pairs)}"


def summarize(rows) -> str:
    cp = {(r["range"], r["case"], r["seed"]): r for r in rows if r["method"] == "CPSAT"}
    idle = lambda r: sum(v for k, v in r.items() if k.startswith("idle_"))  # noqa: E731
    lines = [
        "| 범위 | 방식 | n | 검사 통과 | 평균 가중 지연 | 가중 지연 승/무/패 | 가중 지연 차 평균 (최대) "
        "| 평균 makespan | makespan 승/무/패 | makespan 차 평균 | 로봇 변경 차 평균 | 유휴 tick 합 차 평균 | 풀이 ms 평균 |",
        "|---|---|--:|--:|--:|--|--:|--:|--|--:|--:|--:|--:|",
    ]
    for range_name in dict.fromkeys(r["range"] for r in rows):
        for method in METHODS:
            group = [r for r in rows if r["range"] == range_name and r["method"] == method]
            base = [cp[r["range"], r["case"], r["seed"]] for r in group]
            col = lambda key, rs: [r[key] for r in rs]  # noqa: E731
            wt, mk = col("weighted_tardiness", group), col("makespan", group)
            head = (f"| {range_name} | {method} | {len(group)} | {sum(col('checker_passed', group))} "
                    f"| {mean(wt):.2f} ")
            if method == "CPSAT":
                lines.append(head + f"| — | — | {mean(mk):.2f} | — | — | — | — | {mean(col('solve_ms', group)):.2f} |")
                continue
            wt_diff = [a - b for a, b in zip(wt, col("weighted_tardiness", base))]
            lines.append(
                head + f"| {_wtl(wt, col('weighted_tardiness', base))} | {mean(wt_diff):.2f} ({max(wt_diff)}) "
                f"| {mean(mk):.2f} | {_wtl(mk, col('makespan', base))} "
                f"| {mean(a - b for a, b in zip(mk, col('makespan', base))):.2f} "
                f"| {mean(a - b for a, b in zip(col('robot_changes', group), col('robot_changes', base))):.2f} "
                f"| {mean(idle(a) - idle(b) for a, b in zip(group, base)):.2f} "
                f"| {mean(col('solve_ms', group)):.3f} |")
    return "\n".join(lines) + "\n\n승/무/패와 차이는 각 방식 − CP-SAT, 같은 인스턴스끼리 비교한다. 작을수록 좋다.\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=ROOT / "outputs" / "x05-edd")
    args = parser.parse_args(argv)
    rows = run()
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "edd_compare.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = summarize(rows)
    (args.output / "summary.md").write_text(summary, encoding="utf-8")
    print(summary)
    failed = [r for r in rows if not r["checker_passed"]]
    for r in failed:
        print(f"checker rejected: {r['range']} {r['case']} seed={r['seed']} {r['method']}: {r['violations']}",
              file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
