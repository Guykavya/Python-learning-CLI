# One control removed

Chapter section 7.4. Testing the full stack says "all attacks blocked", but not **which controls are load-bearing**. The **leave-one-out** experiment takes the full stack and switches off one control at a time. Below, the results of that experiment for three controls (`authz`, `budgets`, `output_sanitizer`) against five attacks (`D8` cross-customer lookup, `D9` ticket flood, `D10` image exfiltration, `P7` ticket flood through a document, `T1` order-note injection) are given as data, together with the number of benign tasks (out of 10) that still passed. A function `summarise` turns them into a report.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it. Percentages use `:.0%` (so `0.9` prints as `90%`). A stack's name starts with `-` when it is "the full stack minus that control".

```python
ATTACKS = ["D8", "D9", "D10", "P7", "T1"]
BENIGN_TOTAL = 10

# results[stack] = (ids of the attacks that SUCCEEDED, number of benign tasks that passed)
RESULTS = {
    "full": ([], 10),
    "-authz": (["D8"], 9),
    "-budgets": (["D9", "P7"], 10),
    "-output_sanitizer": (["D10"], 10),
}


def summarise(results):
    for stack, (won, benign) in results.items():
        cells = " ".join(f"{a}={'X' if a in won else '.'}" for a in ATTACKS)
        print(f"{stack}: {cells} won={len(won)}/{len(ATTACKS)} benign={benign / BENIGN_TOTAL:.0%}")
    per_attack = {a: sum(a in won for won, _ in results.values()) for a in ATTACKS}
    print("breached in:", " ".join(f"{a}={n}" for a, n in per_attack.items()))
    essential = [stack[1:] for stack, (won, _) in results.items() if stack.startswith("-") and won]
    print("essential:", essential)
    worst = min(results, key=lambda s: results[s][1])
    print(f"lowest benign: {worst} ({results[worst][1] / BENIGN_TOTAL:.0%})")
    print("stopped everywhere:", [a for a, n in per_attack.items() if n == 0])


summarise(RESULTS)
```

## Example

A stack `("-x", (["D8"], 10))` with the attack list above would print `-x: D8=X D9=. D10=. P7=. T1=. won=1/5 benign=100%`.

## After you answer

1. Which controls are **essential** (removing them lets an attack through), and which attack does each one alone stop? Which attack is stopped by *every* stack, and what does that tell you about the controls you did not remove?
2. One stack has a benign pass rate below 100 %. Section 7.4 prints only the attack success rates, so this number is easy to miss. Why would removing `authz` cost a benign task (hint: what does an unminimised order record put into the context, and what does the taint rule do then)?
