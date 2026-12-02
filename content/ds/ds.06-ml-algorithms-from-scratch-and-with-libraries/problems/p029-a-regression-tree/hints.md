## Hint 1

The classification tree of p025 keeps running **class counts**. What running sums give the variance of every left part at once?

## Hint 2

```text
order by x_f; s = cumsum(y)[:-1]; s2 = cumsum(y**2)[:-1]; nl = 1..n-1; nr = n - nl
var_left  = s2/nl - (s/nl)**2
var_right = (tot2 - s2)/nr - ((tot - s)/nr)**2
gain = var_parent - (nl*var_left + nr*var_right)/n
leaf value = mean of y in the node
```
