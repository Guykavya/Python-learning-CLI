## Hint 1

Which values computed in `forward` does `backward` need again? (`x̂` and `inv_std`.) Store them on `self`. Over which axis is every
mean and sum taken: rows (the batch) or columns (the features)?

## Hint 2

Why is `dx` not simply `dout · γ · inv_std`? Changing one `x[i, j]` moves the mean and the variance of column `j`, and so moves
**every** output in that column. The two extra sums are those indirect paths: one through `μ`, one through `σ²`.

## Hint 3

```text
forward(x, train):
    if train:
        if N < 2: raise ValueError
        mu, var = x.mean(0), x.var(0); inv_std = 1/sqrt(var+eps); xhat = (x-mu)*inv_std
        running_mean = (1-m)*running_mean + m*mu
        running_var  = (1-m)*running_var  + m*var*N/(N-1)
    else:
        xhat = (x-running_mean)/sqrt(running_var+eps)
    return gamma*xhat + beta
backward(dout):
    dgamma = sum(dout*xhat, 0); dbeta = sum(dout, 0); dxhat = dout*gamma
    return inv_std/N * (N*dxhat - sum(dxhat,0) - xhat*sum(dxhat*xhat,0))
```
