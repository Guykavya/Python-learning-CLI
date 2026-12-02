## Hint 1

Four candidates, one recipe: **a predict function** and **a size in bytes**. If you write one inner helper that turns
`(name, predict, size_bytes)` into a `Row` (accuracy, then `bench`), what is left for each candidate?

## Hint 2

Candidates 2 and 3 must be made from **copies** (`copy.deepcopy`, or `quantize_dynamic`'s default). For pruning, walk the layers, and for
each `nn.Linear` replace the weight with the pruned NumPy array (`layer.weight.numpy()` gives it; copy back with `copy_` under
`torch.no_grad()`). For ONNX, use a `tempfile.TemporaryDirectory()`, export, measure the file with `os.path.getsize` and open a session.

## Hint 3

```text
def row(name, predict, size_bytes): acc = mean(argmax(predict(X)) == y); t = bench(predict, X[:32], warmup=2, repeat=repeat, clock=clock)
                                    return Row(name, size_bytes / 1024, acc, t["p50"], t["p95"])
rows = [row("fp32", torch_predict(model), state_bytes(model)),
        row("int8", torch_predict(q), state_bytes(q)),                # q = quantize_dynamic(copy)
        row("pruned50", torch_predict(pruned), state_bytes(pruned)),  # pruned = deepcopy with pruned Linear weights
        row("onnx", onnx_predict, os.path.getsize(path))]
return rows, to_markdown(rows, pareto_front(rows))
```
