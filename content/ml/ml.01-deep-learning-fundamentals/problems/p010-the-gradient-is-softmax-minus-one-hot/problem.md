# The gradient is softmax minus one-hot

Chapter section 4.3. For the **mean** cross-entropy over `N` examples, `L = −(1/N) Σ_i log softmax(z_i)[y_i]`, the derivative with
respect to the logits has a famous simple form:

```text
∂L/∂z = (softmax(z) − one_hot(y)) / N          shape (N, C), the same as z
```

Write `ce_grad(z, y)`:

- `z`: logits `(N, C)`; `y`: integer labels `(N,)`.
- Return the gradient as a float array of shape `(N, C)`.
- Use a **stable** softmax (subtract the row max): the tests use logits up to 1000.

The test checks every entry against central finite differences of the mean loss, so the scale (`/ N`) must be right.

## Example

```text
ce_grad(np.array([[0.0, np.log(3.0)]]), np.array([1]))
    softmax = [0.25, 0.75], one_hot = [0, 1], N = 1     ->  [[0.25, -0.25]]

ce_grad(np.array([[0.0, np.log(3.0)], [0.0, 0.0]]), np.array([1, 0]))
    row 0: [0.25, -0.25] / 2,  row 1: ([0.5, 0.5] - [1, 0]) / 2   ->  [[0.125, -0.125], [-0.25, 0.25]]
```
