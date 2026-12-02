# Fix the bias gradient

Chapter sections 6.3 and 6.6. A classmate wrote a small two-layer network (3 inputs, tanh hidden layer, softmax cross-entropy) as plain
functions: `init_params`, `forward`, `cross_entropy`, `backward`, `loss_and_grads` and `train`. They report:

> "It trains: the loss goes down. But it is slow, and when I train on bigger batches it gets slower still."

`solution.py` holds their code exactly. Run a gradient check on it (the chapter's `numerical_grad`, or your `grad_check` from p019),
find the bug and fix it. **Change only what is wrong**; the function names, arguments and return values stay the same.

What the code promises:

- `loss_and_grads(X, y, params)` returns `(mean cross-entropy, grads)`, where `grads` is a dict with the keys and shapes of `params`.
- `backward(dlogits, cache, params)` receives `dlogits` for the **mean** loss, so `dlogits = (softmax − one_hot) / N` already
  contains the `1/N`.

The test compares every gradient with central finite differences (`eps = 1e-6`) on batches of 8 rows, using
`|a − n| / max(|a| + |n|, 1e-3) < 1e-6`. The bug may appear in more than one line.

## Example

```text
X has 8 rows. Gradient check of the given code:
W1, W2: fine (error below 1e-6)
b1, b2: wrong; the numerical gradient is 8.00 times the analytic one
```

## After you fix it

Why did the classmate's network still learn, and why did a larger batch make it slower?

<details><summary>Answer</summary>

The bias gradient pointed the right way but was `N` times too small, so the biases moved `N` times more slowly than they should; the
weights were correct and did most of the work. A larger batch means a larger `N` and an even smaller bias step. A bug like this lowers the
loss, so only a gradient check finds it.

</details>
