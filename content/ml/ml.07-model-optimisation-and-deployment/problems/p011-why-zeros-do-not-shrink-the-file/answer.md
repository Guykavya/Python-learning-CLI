## Model answer

**1.** A saved model is a **dense** array: every weight has a slot, and a zero takes four bytes (float32) like any other number. Pruning
only changes the **values**, not the **shape**, so the file has exactly the same number of bytes. The runtime does the same: a dense
matrix multiplication multiplies by every entry and does not look at the values, so a zero costs the same time as any other weight.
(A compressor like zip would shrink the file on disk, but the model in memory and the arithmetic stay dense.)

**2.** For zeros to pay off you need two changes. In **storage**, a sparse format that stores only the non-zero values plus their
positions (indices cost bytes too, so it only wins at high sparsity, often above 70-90%). In the **runtime**, sparse matrix kernels (or hardware with
structured-sparsity support) that skip the zeros; they are rarely faster than dense kernels at moderate sparsity. Without both, the
zeros are just numbers.

**3.** Structured pruning removes **whole neurons**: a row of one matrix and the matching column of the next. The matrices become
physically smaller dense matrices, so the file has fewer numbers and the multiplication does fewer MACs, with the same plain dense code.
There is nothing to skip, because nothing is there.

**4.** In order: (1) **train a smaller architecture** if the model was bigger than the task needs (section 4.4, the 32-unit model is
300 times smaller); (2) **quantise** (int8 gives about 4x in the file with no runtime change for storage); (3) **structured pruning**
followed by a short fine-tune; (4) **distillation** into a small student when accuracy matters. Unstructured pruning comes last, and
only with a sparse runtime. Measure the **file** and the **latency** after each step.

**Checklist: your answer should mention**
- [ ] ★ dense storage keeps a 4-byte slot for every weight, zero or not, so the file does not shrink
- [ ] a dense matmul does the same work whatever the values are, so latency does not change
- [ ] zeros pay off only with a sparse format **and** sparse kernels, usually at high sparsity
- [ ] ★ structured pruning (or a smaller architecture) shrinks the matrices: size and latency both fall
- [ ] with a fixed runtime: smaller architecture, quantise, structured pruning, distil; measure each step

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
