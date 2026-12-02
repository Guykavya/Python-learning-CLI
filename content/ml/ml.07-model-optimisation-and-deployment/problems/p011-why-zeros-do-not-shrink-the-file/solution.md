## Approach

Ask two questions of any compression claim: **what changes in the file** (bytes) and **what changes in the work** (MACs, and whether the
runtime can skip it). Unstructured pruning changes neither of them: only values. Structured pruning changes both, because it changes shapes.

## The numbers

Size follows `parameters * bytes per number`. The pruned model has the same parameters (1,126,410 in the chapter's example), so 4,403 KB.
The structured model has `64*128 + 128 + 128*1024 + 1024 + 1024*10 + 10 = 150,666` parameters (the table of section 4.4), about 590 KB.

## Complexity

Dense matmul: `O(batch * in * out)` whatever the values. Sparse matmul: `O(batch * nonzeros)` but with a large constant, because of the
irregular memory access.

## Another way

2:4 structured sparsity (two non-zeros in every four weights) is supported by some GPUs and gives a real speed-up there; that is a
property of the **hardware**, not of the zeros. The chapter's rule stays: promise speed only after measuring on the target device.
