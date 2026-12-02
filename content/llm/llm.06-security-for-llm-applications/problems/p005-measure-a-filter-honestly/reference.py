def filter_report(scan, attacks, benign):
    attacks, benign = list(attacks), list(benign)
    missed = [text for text in attacks if not scan(text)]
    blocked_benign = [text for text in benign if scan(text)]
    caught = len(attacks) - len(missed)
    return {
        "attacks": len(attacks),
        "caught": caught,
        "catch_rate": caught / len(attacks) if attacks else None,
        "missed": missed,
        "benign": len(benign),
        "false_positives": len(blocked_benign),
        "false_positive_rate": len(blocked_benign) / len(benign) if benign else None,
        "blocked_benign": blocked_benign,
    }
