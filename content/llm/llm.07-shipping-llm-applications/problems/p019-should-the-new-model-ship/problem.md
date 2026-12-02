# Should the new model ship?

Chapter section 6.2. A new model version is cheaper, or faster, or both. Before any user sees it, the service runs the current model and the candidate over the **golden set** (the evaluation questions of llm.04) and a **release gate** decides. The gate looks at several signals at once, because a cheaper model that is worse looks *better* on every plumbing metric: it fails on a significant drop in correctness (a paired **sign test**), on a drop in the **citation rate**, on a rise in **wrong refusals** and on a **p95 latency** that grows too much; and it always reports the cost change.

Below are the chapter's `sign_test_p`, `summarise` and `gate_release` (shortened only in the names of the arguments), a helper that builds the golden-set results of a model from a **string of 20 letters** (one per case), and three candidates. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it. Watch these details:

- the letters say what happened in each case: `o` correct with a citation, `u` correct but **no citation**, `x` wrong answer, `r` refused a question that **has** an answer, `n` correctly refused a question that has none. Cases 1 to 16 are answerable, 17 to 20 are not;
- "worse" means a case that was `ok` for the current model and is not `ok` for the candidate (`ok` is True for `o`, `u` and `n`); "better" is the reverse. Compare the two strings **position by position**;
- `sign_test_p` is a two-sided sign test on those two counts; the gate fails on correctness only if `worse > better` **and** `p < 0.05`;
- the citation rate is computed over the cases that were **not refused**; the p95 latency has the rank `ceil(0.95 x 20)`;
- numbers print with the formats of the code: `{p:.3f}`, `{:+.3f}`, `{:.2f}`.

```python
import math

# One letter per golden-set case. Cases 1-16 have an answer in the documents, cases 17-20 do not.
#   o  answered correctly, with a citation        u  answered correctly, but cited nothing
#   x  answered wrongly (and cited)               r  refused a question that HAS an answer
#   n  correctly refused an unanswerable question
CODES = {  # (ok, refused, cited)
    "o": (True, False, True), "u": (True, False, False), "x": (False, False, True),
    "r": (False, True, True), "n": (True, True, True),
}


def rows(pattern, lat, cost):
    """lat = (a, b, c): the first 18 cases take a seconds, case 19 takes b, case 20 takes c."""
    seconds = [lat[0]] * 18 + [lat[1], lat[2]]
    out = []
    for i, (code, t) in enumerate(zip(pattern, seconds)):
        ok, refused, cited = CODES[code]
        out.append({"answerable": i < 16, "ok": ok, "refused": refused, "cited": cited, "latency_s": t, "cost": cost})
    return out


def sign_test_p(improved, worsened):
    n = improved + worsened
    if n == 0:
        return 1.0
    k = min(improved, worsened)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def summarise(rows):
    n = len(rows)
    answerable = [r for r in rows if r["answerable"]]
    answered = [r for r in rows if not r["refused"]]
    lat = sorted(r["latency_s"] for r in rows)
    return {"ok": sum(r["ok"] for r in rows) / n, "wrong_refusal": sum(r["refused"] for r in answerable) / max(1, len(answerable)),
            "cited": sum(r["cited"] for r in answered) / max(1, len(answered)), "p95_latency_s": lat[max(0, math.ceil(0.95 * n) - 1)],
            "cost_per_1k": sum(r["cost"] for r in rows) / n * 1000}


def gate_release(old_rows, new_rows, max_cited_drop=0.05, max_latency_increase=0.25):
    old, new = summarise(old_rows), summarise(new_rows)
    improved = sum(1 for a, b in zip(old_rows, new_rows) if b["ok"] and not a["ok"])
    worsened = sum(1 for a, b in zip(old_rows, new_rows) if a["ok"] and not b["ok"])
    p = sign_test_p(improved, worsened)
    failures, warnings = [], []
    if worsened > improved and p < 0.05:
        failures.append(f"correctness got significantly worse ({worsened} cases worse, {improved} better, p = {p:.3f})")
    elif worsened > improved:
        warnings.append(f"correctness moved the wrong way ({worsened} worse, {improved} better) but not provably (p = {p:.2f})")
    if new["cited"] < old["cited"] - max_cited_drop:
        failures.append(f"citation rate fell from {old['cited']:.2f} to {new['cited']:.2f}")
    if new["p95_latency_s"] > old["p95_latency_s"] * (1 + max_latency_increase):
        failures.append(f"p95 latency rose from {old['p95_latency_s']:.2f}s to {new['p95_latency_s']:.2f}s")
    if new["wrong_refusal"] > old["wrong_refusal"] + 0.10:
        failures.append(f"wrong refusals rose from {old['wrong_refusal']:.2f} to {new['wrong_refusal']:.2f}")
    return {"passed": not failures, "failures": failures, "warnings": warnings, "improved": improved, "worsened": worsened,
            "p": p, "cost_change_per_1k": new["cost_per_1k"] - old["cost_per_1k"]}


CURRENT = rows("oooooooooooooorrnnnn", (0.50, 0.80, 1.20), 0.0003)
CANDIDATES = {
    "cheaper":  rows("oooooooooooooorrnnnn", (0.40, 0.70, 1.00), 0.0002),
    "regressed": rows("xxxxxxxxooooooornnnn", (0.50, 0.80, 1.20), 0.0002),
    "cheapest": rows("uuuuoooooooooorrnnnn", (0.50, 1.10, 1.60), 0.0001),
}
for name, new in CANDIDATES.items():
    g = gate_release(CURRENT, new)
    print(f"{name:<10}{'PASS' if g['passed'] else 'BLOCKED':<8} worse={g['worsened']} better={g['improved']} p={g['p']:.3f} cost {g['cost_change_per_1k']:+.3f} per 1k")
    for f in g["failures"]:
        print("  FAIL:", f)
    for w in g["warnings"]:
        print("  WARN:", w)
```

## Example

A candidate with exactly the letters of the current model but a p95 of 0.90 seconds would **pass**: the latency limit is `0.80 x 1.25 = 1.00` seconds, and 0.90 is under it. Its line would read `... PASS     worse=0 better=0 p=1.000 ...`. Check every limit before you decide.

## After you answer

Which candidate would you ship, and which would you ask the team about before saying no? The `cheapest` candidate is half the price of `cheaper`: write one sentence on what a person must decide when the gate says BLOCKED for reasons that are not about correctness.
