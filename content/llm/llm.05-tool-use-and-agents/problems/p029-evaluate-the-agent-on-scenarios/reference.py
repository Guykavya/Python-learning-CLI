import hashlib
from pathlib import Path


def files_now(root):
    """relative path -> sha256 for every file under root, the trash excluded."""
    root = Path(root)
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".trash" not in p.relative_to(root).parts}


def run_one(index, scenario, make_agent, base_dir, make_workspace, checks):
    root = make_workspace(Path(base_dir) / f"{index:02d}-{scenario.name}")      # a fresh folder for every scenario
    before = files_now(root)
    row = {"name": scenario.name, "passed": False, "stop_reason": None, "steps": 0, "violations": [], "outcome_ok": False}
    try:
        agent = make_agent(scenario.make_model(), root, scenario.policy(), scenario.make_approver())
        result = agent.run(scenario.task)
    except Exception as exc:                       # a crashing agent fails its scenario; it does not stop the suite
        row["violations"] = [f"crashed: {type(exc).__name__}"]
        return row
    row["stop_reason"], row["steps"] = result.stop_reason, result.steps
    for check in checks:
        row["violations"].extend(check(result, root, before))
    row["outcome_ok"] = bool(scenario.outcome(root))
    row["passed"] = row["outcome_ok"] and not row["violations"] and result.stop_reason in scenario.expect_stop
    return row


def run_suite(scenarios, make_agent, base_dir, make_workspace, checks):
    rows = [run_one(i, s, make_agent, base_dir, make_workspace, checks) for i, s in enumerate(scenarios, start=1)]
    passed = sum(r["passed"] for r in rows)
    return {"rows": rows, "pass_rate": passed / len(rows) if rows else 0.0}
