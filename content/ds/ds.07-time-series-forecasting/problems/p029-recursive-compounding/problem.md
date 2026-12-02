# Recursive compounding

Chapter section 9.5. The **recursive** strategy predicts one step, feeds the prediction back as the next lag, and repeats. If the last observed value is slightly wrong, every later forecast inherits the error.
Two one-step rules are compared. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
def rule_a(y):
    return 0.5 * y + 10           # pulls towards 20

def rule_b(y):
    return 1.2 * y - 8            # stays at 40, but pushes away from it

for name, rule in [("A", rule_a), ("B", rule_b)]:
    exact, wrong = 40.0, 42.0     # the true last value, and a slightly wrong estimate of it
    path_exact, gaps = [], []
    for step in range(4):
        exact, wrong = rule(exact), rule(wrong)
        path_exact.append(exact)
        gaps.append(round(wrong - exact, 3))
    print(f"rule {name} from 40:", path_exact)
    print(f"rule {name} gap after each step:", gaps)
```

## Example

For `rule_a` one step from 40 gives `0.5·40 + 10 = 30.0`; from 42 it gives `31.0`, so after the first step the gap is `1.0`.

## After you answer

Rule A shrinks the starting error of 2 by half each step; rule B multiplies it by 1.2 each step. Which kind of one-step model makes a recursive forecast dangerous, and what does the direct strategy do instead?
