- **No `keepdim`.** `x - x.mean(1)` on a `(2, 2)` tensor broadcasts the row means along the wrong axis (it subtracts them column-wise)
  and gives a wrong answer **without an error**, because the shape `(2,)` happens to fit. On non-square inputs it raises.
- **`torch.std` default.** `x.std(dim)` divides by `n - 1` (the sample std). The example then gives `±0.7071` instead of `±1`.
- **Taking the square root of the distances.** The problem asks for squared distances (they are what k-means and kernels use).
- **Indexing the wrong way round.** `a[None, :, :] - b[:, None, :]` gives an `(m, n)` result, the transpose of what was asked.
- **Loops.** Two Python loops over the pairs give the right numbers but are hundreds of times slower (section 1.7 and section 8.2).
