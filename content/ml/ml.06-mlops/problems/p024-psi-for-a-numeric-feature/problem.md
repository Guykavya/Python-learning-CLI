# PSI for a numeric feature

Chapter section 7.2. The **population stability index** compares the distribution of one feature in a reference sample (the training
data) with a current window. Cut the feature into bins, take the share of each sample in each bin, and add up

`PSI = sum over bins of (cur_share - ref_share) * ln(cur_share / ref_share)`

`0` means identical. Rules of thumb: below 0.1 stable, 0.1 to 0.25 moderate, above 0.25 a major shift.

Write `psi_numeric(ref, cur, edges, eps=1e-4)`:

- `edges` are the bin edges, given by the caller (usually the reference's deciles, with `-inf` and `+inf` as the outer edges);
- `ref_share[i] = np.histogram(ref, edges)[0][i] / len(ref)`, the same for `cur`;
- **clip both share arrays from below at `eps`**, so that an empty bin gives a finite number instead of `log(0)`;
- return the sum as a plain `float`.

## Example

```python
ref = [1, 2, 3, 4, 5, 6, 7, 8]
edges = [-inf, 3.5, 6.5, inf]                       # three bins
psi_numeric(ref, ref, edges)                        # 0.0
psi_numeric(ref, [1, 2, 3, 4, 5, 7, 8, 9], edges)   # shares 3/8, 2/8, 3/8 against 3/8, 3/8, 2/8: 0.25 * ln(1.5) = 0.101366
```
