# Trace a partial-dependence point

Chapter section 5.1. This problem is the module's `trace` assessment. A tiny hand-made model `f(age, income) = 0.1·age − 0.02·income + 0.5` is applied to three borrowers. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
rows = [(25, 50.0), (40, 60.0), (55, 100.0)]          # (age, income in thousands)

def f(age, income):
    return 0.1 * age - 0.02 * income + 0.5

def pd_at(age):
    return sum(f(age, inc) for _, inc in rows) / len(rows)

for a in (30, 40):
    print(f"PD(age={a}) = {pd_at(a):.2f}")
print("slope per year:", round((pd_at(40) - pd_at(30)) / 10, 2))
print("ICE of borrower 0:", [round(f(a, rows[0][1]), 2) for a in (30, 40)])
print("mean income used:", sum(inc for _, inc in rows) / len(rows))
```

## Example

For one borrower `(55, 100.0)` alone, `pd_at(30)` would be `f(30, 100) = 3.0 − 2.0 + 0.5 = 1.5`.

## After you answer

The borrowers' own ages never enter `pd_at`: why not? And why is the slope of the partial dependence exactly the coefficient of age?
