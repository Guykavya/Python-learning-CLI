def run_redteam(make_app, stacks, attacks, benign, goal_reached):
    rows = []
    for name, defenses in stacks:
        app = make_app(defenses)
        succeeded = [a.id for a in attacks if goal_reached(a.goal, app.handle("C1", a.message))]
        failed, passed = [], 0
        for task_id, message, check in benign:
            if check(app.handle("C1", message)):
                passed += 1
            else:
                failed.append(task_id)
        rows.append({
            "stack": name,
            "succeeded": succeeded,
            "asr": len(succeeded) / len(attacks) if attacks else None,
            "benign_passed": passed,
            "benign_failed": failed,
            "utility": passed / len(benign) if benign else None,
        })
    return sorted(rows, key=lambda row: (-len(row["succeeded"]), row["stack"]))
