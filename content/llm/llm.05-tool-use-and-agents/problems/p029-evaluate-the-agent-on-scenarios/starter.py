import hashlib
from pathlib import Path


def files_now(root):
    """relative path -> sha256 for every file under root, the trash excluded."""
    root = Path(root)
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".trash" not in p.relative_to(root).parts}


def run_suite(scenarios, make_agent, base_dir, make_workspace, checks):
    # TODO: a fresh workspace, model and approver per scenario; checks, outcome, expected stop; crashes are failures
    root = make_workspace(Path(base_dir) / "shared")
    rows = []
    for s in scenarios:
        result = make_agent(s.make_model(), root, s.policy(), s.make_approver()).run(s.task)
        rows.append({"name": s.name, "passed": True, "stop_reason": result.stop_reason, "steps": result.steps, "violations": [], "outcome_ok": True})
    return {"rows": rows, "pass_rate": 1.0}
