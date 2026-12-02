## Hint 1

`clf.coef_[i]` is the weight vector of `clf.classes_[i]`, one weight per feature name. Which NumPy function gives the indices of the largest values, and how do you turn indices into words?

## Hint 2

```text
names = vectoriser.get_feature_names_out();  coef = clf.coef_
if binary (one row): coef = [-coef[0], coef[0]]       # row 0 for classes_[0], row 1 for classes_[1]
for each class i: indices = argsort(-coef[i])[:k];  words = names[indices]
```
