# Two linear SVMs

Chapter section 9.4. `SVC(kernel="linear")` and `LinearSVC()` are both called "linear SVMs", but by default they minimise **different**
objectives:

```text
SVC(kernel="linear"):  ½‖w‖²            + C Σ max(0, 1 − y f(x))          b not penalised
LinearSVC() default:   ½(‖w‖² + b'²)    + C Σ max(0, 1 − y f(x))²         squared hinge; the intercept is a weight on a constant
                                                                           column of value intercept_scaling, so it IS penalised
```

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. The `get_params()` values are the documented defaults
of scikit-learn 1.9.

```python
from sklearn.svm import SVC, LinearSVC

a, b = SVC(kernel="linear"), LinearSVC()
pa, pb = a.get_params(), b.get_params()
print("LinearSVC loss:", pb["loss"])
print("LinearSVC penalty:", pb["penalty"])
print("LinearSVC intercept_scaling:", pb["intercept_scaling"])
print("SVC has a 'loss' parameter:", "loss" in pa)
print("same default C:", pa["C"] == pb["C"])
squared = pb["loss"] == "squared_hinge"
penalised_b = pb["intercept_scaling"] < 10
print("same objective by default:", not squared and not penalised_b)
fixed = LinearSVC(loss="hinge", intercept_scaling=100)
print("after loss='hinge', intercept_scaling=100:", fixed.get_params()["loss"], fixed.get_params()["intercept_scaling"])
```

## Example

`print("x:", 1 == 1.0)` prints `x: True`.

## After you answer

The chapter printed weights about `[0.58, 0.40]` for the default `LinearSVC` against `[1.22, 0.79]` for `SVC`. Which of the two differences
in the objective makes the weights smaller, and why does a large `intercept_scaling` remove the other one?
