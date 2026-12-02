# Stratified by default

Chapter section 10. When you write `cv=5`, scikit-learn chooses the splitter for you with the helper `check_cv`: **stratified** folds for a classifier with class labels, plain `KFold` for everything else. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
import numpy as np
from sklearn.model_selection import check_cv

y_class = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1]
y_price = [1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5, 10.5]

print(type(check_cv(5, y_class, classifier=True)).__name__)
print(type(check_cv(5, y_price, classifier=False)).__name__)
print(type(check_cv(5, y_class, classifier=False)).__name__)
print(type(check_cv(5, y_price, classifier=True)).__name__)

cv = check_cv(5, y_class, classifier=True)
print(cv.get_n_splits(), [sum(y_class[i] for i in test) for _, test in cv.split(np.zeros(10), y_class)])
print(type(check_cv(None, y_class, classifier=True)).__name__, check_cv(None).get_n_splits())
```

Reminders: `y_price` has continuous values, so scikit-learn does not treat it as class labels even when `classifier=True`. With `y_class` perfectly balanced (five 0s, five 1s) and 5 stratified folds of 2 test rows each, every fold gets the same share of 1s. `cv=None` means the default of 5 folds.

## Example

`type(check_cv(3, [0, 1, 0, 1, 0, 1], classifier=True)).__name__` is `StratifiedKFold`.

## After you answer

- Why does stratification matter more for a rare class (2 percent positives) than for a balanced one?
