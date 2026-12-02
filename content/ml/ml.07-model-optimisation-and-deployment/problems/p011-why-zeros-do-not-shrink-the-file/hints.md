## Hint 1

What does a weights file store for a weight that is zero? And what does a normal matrix multiplication do when it meets a zero?

## Hint 2

For part 3, compare the shapes of the matrices before and after structured pruning. For part 4, remember the 32-unit model of section 4.4
and what quantisation promises by arithmetic.

## Hint 3

```text
1. dense array: 4 bytes per slot, zero or not; dense matmul does the same MACs
2. sparse storage (values + indices) AND sparse kernels; only wins at high sparsity
3. smaller dense matrices: fewer numbers, fewer MACs, plain dense code
4. smaller architecture -> quantise -> structured pruning (+ fine-tune) -> distillation -> unstructured pruning last
```
