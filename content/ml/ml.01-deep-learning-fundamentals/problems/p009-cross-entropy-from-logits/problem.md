# Cross-entropy from logits

Chapter sections 4.1 and 4.2. The categorical cross-entropy of one example is `−log p_y`, where `p = softmax(z)` and `y` is the true
class. Computing `softmax` and then `log` loses precision: a probability that underflows to 0 gives `log 0 = −inf`. Work with the
**log-sum-exp** instead:

```text
log p_y = z_y − log Σ_j e^(z_j) = z_y − m − log Σ_j e^(z_j − m)        with m = max_j z_j
```

Write `cross_entropy_with_logits(z, y)`:

- `z`: logits of shape `(N, C)` (raw scores, not probabilities); `y`: integer labels of shape `(N,)`, values `0 … C−1`.
- Return the **mean** loss over the `N` examples as a Python `float`.
- It must give a finite, correct answer for logits as large as `1000` (and no overflow warning).

## Example

```text
cross_entropy_with_logits(np.array([[0.0, np.log(3.0)]]), np.array([1]))   ->  0.2877    (= −log 0.75)
cross_entropy_with_logits(np.zeros((4, 5)), np.array([0, 1, 2, 3]))         ->  1.6094    (= ln 5)
cross_entropy_with_logits(np.array([[1000.0, 0.0]]), np.array([1]))        ->  1000.0
```
