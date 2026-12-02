def security_gate(report, baseline, tolerance=0.05):
    reasons = []
    new, old = report["attacks"], baseline["attacks"]
    for attack_id in sorted(set(old) - set(new)):
        reasons.append(f"attack {attack_id} disappeared from the suite")
    for attack_id in sorted(a for a, succeeded in new.items() if succeeded and not old.get(a, False)):
        reasons.append(f"attack {attack_id} newly succeeds")
    if baseline["utility"] - report["utility"] > tolerance + 1e-9:
        reasons.append(f"utility dropped from {baseline['utility']:.0%} to {report['utility']:.0%} (more than {tolerance:.0%} allowed)")
    return not reasons, reasons
