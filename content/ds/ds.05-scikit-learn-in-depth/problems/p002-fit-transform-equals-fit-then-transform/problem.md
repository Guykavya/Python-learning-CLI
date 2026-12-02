# fit_transform equals fit then transform

Chapter section 1. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
import numpy as np
from sklearn.preprocessing import MinMaxScaler

X = np.array([[2.0], [4.0], [6.0], [10.0]])

a = MinMaxScaler().fit_transform(X)

s = MinMaxScaler()
s.fit(X)
b = s.transform(X)

print(a.ravel().tolist())
print(b.ravel().tolist())
print(bool((a == b).all()))
print(s.data_min_.tolist(), s.data_max_.tolist())
print(s.transform([[12.0]]).ravel().tolist())
```

`MinMaxScaler` maps the training minimum to 0 and the training maximum to 1: `(x - min) / (max - min)`. Every number here is exact in binary arithmetic, so there is no rounding noise.

## Example

For `X = [[0.0], [4.0]]` the scaled column is `[0.0, 1.0]`, and the row `[[8.0]]` becomes `[2.0]`.

## After you answer

- Why is `1.25` a legal output? Which of the two numbers you printed was *learned*, and from which rows?
