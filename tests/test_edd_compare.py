import importlib.util
from pathlib import Path

from shipyard import scheduler
from shipyard.constraints import build_constraints
from shipyard.contracts import Policy

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("edd_compare", ROOT / "evaluation" / "edd_compare.py")
edd_compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edd_compare)


def test_d01_dispatch_plans_pass_checker_with_cpsat_tardiness():
    rows = {r["method"]: r for r in edd_compare.run(seeds=(), cases=("D01",))}
    assert set(rows) == {"CPSAT", "EDD", "ATC"}
    assert all(r["checker_passed"] for r in rows.values()), rows
    assert {r["weighted_tardiness"] for r in rows.values()} == {0}


def test_fixed_seeds_reproduce_rows():
    without_time = lambda rows: [{k: v for k, v in r.items() if k != "solve_ms"} for r in rows]  # noqa: E731
    first = edd_compare.run(seeds=range(1, 6), cases=())
    assert without_time(first) == without_time(edd_compare.run(seeds=range(1, 6), cases=()))
    assert any(r["weighted_tardiness"] > 0 for r in first)  # seeds really perturb D01


def test_metrics_match_solver_objectives():
    policy = Policy()
    for seed in range(1, 6):
        snapshot = edd_compare.make_instance(seed, "tight")
        constraints = build_constraints(snapshot, policy)
        plan = scheduler.solve(snapshot, constraints, policy)
        m = edd_compare.metrics(snapshot, constraints, plan)
        assert [m["weighted_tardiness"], m["robot_changes"]] == plan.solver_result.objective_values[:2]
