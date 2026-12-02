# Build: the optimisation kit and report

Chapter section 9 (the project). Put the chapter together: take one trained model, make **four candidates**, measure each one honestly,
find the Pareto front and write the table that tells the team what the trade-off is.

`solution.py` already contains the pieces from earlier problems (`Row`, `bench` with an injected clock, `prune_by_magnitude`,
`dominates`, `pareto_front`, `to_markdown`, `state_bytes`, `torch_predict`, `export_onnx`). Write one function:

## `optimise_and_report(model, X, y, clock=time.perf_counter, repeat=10)`

`model` is a trained `nn.Sequential(Linear, ReLU, Linear)` for 64-feature inputs; `X` is a `float32` array `(n, 64)`, `y` the integer
labels. Return `(rows, markdown)`. `rows` is a list of four `Row` objects, **in this order and with these names**:

1. `"fp32"`: the model itself.
2. `"int8"`: a **copy** quantised with `quantize_dynamic(model, {nn.Linear}, dtype=torch.qint8)`.
3. `"pruned50"`: a **copy** in which the weight matrix of every `Linear` has its 50% smallest-magnitude entries set to zero
   (`prune_by_magnitude`; the biases stay).
4. `"onnx"`: the original model exported to a temporary `.onnx` file (`export_onnx`, then ONNX Runtime).

For every row: `size_kb` is the size of the **file you would ship** in KB (for the three PyTorch models `state_bytes(m) / 1024`; for ONNX
the size of the file on disk); `acc` is the accuracy on `X, y`; `p50_ms` and `p95_ms` come from `bench(predict, X[:32], warmup=2,
repeat=repeat, clock=clock)` (pass the clock through; the test uses a fake clock). The original model must not change.

`markdown` is `to_markdown(rows, pareto_front(rows))`: the table with the word `front` in the note column of every row on the front.

The tests train a small digits model, and check that all four candidates exist; int8 is at least 2x smaller and within 0.05 accuracy; the
pruned model has **the same file size** as fp32 (problem 11); ONNX agrees with PyTorch; the latencies come from the fake clock; the table
marks the front computed by `pareto_front`; and the whole report takes under 20 s. Use `torch`, `onnx`, `onnxruntime` (no scikit-learn,
pandas).

## Example

```python
rows, table = optimise_and_report(model, X_test, y_test)
print(table)
# | variant | size KB | acc | p50 ms | p95 ms | note |
# | fp32 | ... | ... |
```
