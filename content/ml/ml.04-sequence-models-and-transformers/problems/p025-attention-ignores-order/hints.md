## Hint 1

Without a mask and without positions, the output for a token depends on its own query and on the **set** of all keys and values. Does
shuffling change that set? Shuffled row `i` holds token `perm[i]`.

## Hint 2

With positions added, shuffled row `i` holds `x[perm[i]] + pos[i]`, while `y2[perm[i]]` came from `x[perm[i]] + pos[perm[i]]`. Are these
the same input? With the causal mask, row `i` sees only rows `0 … i` of the **shuffled** input: is that the same set as before?

## Hint 3

```text
row i of the shuffled output = output of token perm[i]  -> True exactly at column perm[i] = 2, 0, 3, 1
causal row 3 (the last) sees every token, and its query is token perm[3] = 1, exactly like the non-causal y[1]
```
