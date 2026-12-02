## Hint 1

For all items at once, the sum of `r − mu − bu[u]` over each item's ratings is `np.bincount(item_ids, weights=residuals, minlength=n_items)`. How do you get the number of ratings per item with the same function?

## Hint 2

```text
mu = mean(r)
repeat iters times:
    bi = bincount(i, r - mu - bu[u], n_items) / (bincount(i, minlength=n_items) + lam_i)
    bu = bincount(u, r - mu - bi[i], n_users) / (bincount(u, minlength=n_users) + lam_u)
predict = clip(mu + bu[u] + bi[i], 1, 5)
```
