# Performance by group

Chapter section 10.2. A model can be accurate overall and still treat groups differently. The table below checks two groups at the cutoff. Each row is `(group, predicted probability of default, defaulted?)`. An applicant is **declined** when the probability is `>= 0.2`. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
rows = [
    ("A", 0.05, 0), ("A", 0.10, 0), ("A", 0.30, 1), ("A", 0.15, 0), ("A", 0.25, 0), ("A", 0.40, 1),
    ("B", 0.08, 0), ("B", 0.12, 0), ("B", 0.22, 0), ("B", 0.18, 1), ("B", 0.35, 1), ("B", 0.28, 0),
]
CUT = 0.2

def group_table(rows, cut):
    out = {}
    for g in sorted({r[0] for r in rows}):
        part = [r for r in rows if r[0] == g]
        declined = [r for r in part if r[1] >= cut]
        bad = [r for r in part if r[2] == 1]
        good = [r for r in part if r[2] == 0]
        approval = 1 - len(declined) / len(part)
        tpr = sum(1 for r in bad if r[1] >= cut) / len(bad)      # defaulters who were declined
        fpr = sum(1 for r in good if r[1] >= cut) / len(good)    # good applicants who were declined
        out[g] = (approval, tpr, fpr)
    return out

for g, (approval, tpr, fpr) in group_table(rows, CUT).items():
    print(f"group {g}: approval {approval:.2f}, defaulters declined {tpr:.2f}, good applicants declined {fpr:.2f}")
t = group_table(rows, CUT)
print("approval gap:", round(t["A"][0] - t["B"][0], 2), "| gap in good applicants declined:", round(t["A"][2] - t["B"][2], 2))
```

## Example

For a group with probabilities `(0.30, 1), (0.10, 0)` the declined list has one row, approval is `1 − 1/2 = 0.5`, `tpr = 1/1 = 1.00` and `fpr = 0/1 = 0.00`.

## After you answer

The two groups have the same approval rate. Does that mean they are treated alike? Which column shows the difference, and which fairness criterion does it belong to (demographic parity, equal opportunity, calibration)?
