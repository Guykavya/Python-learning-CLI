## Approach

Every candidate is described by **the same three measurements** taken the same way: the saved size, the accuracy on the same test data, and
the latency percentiles from the same `bench`. A small helper `row(name, predict, size_bytes)` guarantees that, so the numbers are
comparable. The pruned model shows the lesson of problem 11 in the table: half of its weights are zero, but the file size is the same
as fp32. The ONNX file is about as big as fp32 and equal in accuracy; its value is the runtime, not the size.

## Code

```python
import contextlib
import copy
import io
import os
import tempfile
import time
from dataclasses import dataclass

import numpy as np
import onnxruntime as ort
import torch
from torch import nn
from torch.ao.quantization import quantize_dynamic


@dataclass(frozen=True)
class Row:
    name: str
    size_kb: float
    acc: float
    p50_ms: float
    p95_ms: float


def bench(fn, x, warmup=3, repeat=10, clock=time.perf_counter):
    for _ in range(warmup):
        fn(x)
    times = []
    for _ in range(repeat):
        t0 = clock()
        fn(x)
        times.append((clock() - t0) * 1e3)
    times.sort()
    return {"p50": times[len(times) // 2], "p95": times[int(len(times) * 0.95)]}


def prune_by_magnitude(weights, fraction):
    out = weights.copy()
    k = int(out.size * fraction)
    if k:
        out.flat[np.argsort(np.abs(out), axis=None, kind="stable")[:k]] = 0.0
    return out


def dominates(a, b, acc_tol=0.0):
    no_worse = a.size_kb <= b.size_kb and a.p50_ms <= b.p50_ms and a.acc >= b.acc - acc_tol
    better = a.size_kb < b.size_kb or a.p50_ms < b.p50_ms or a.acc > b.acc + acc_tol
    return no_worse and better


def pareto_front(rows, acc_tol=0.0):
    return [r for r in rows if not any(dominates(o, r, acc_tol) for o in rows if o is not r)]


def to_markdown(rows, front):
    front_names = {r.name for r in front}
    lines = ["| variant | size KB | acc | p50 ms | p95 ms | note |", "|---|---:|---:|---:|---:|---|"]
    for r in rows:
        lines.append(f"| {r.name} | {r.size_kb:.1f} | {r.acc:.4f} | {r.p50_ms:.3f} | {r.p95_ms:.3f} | {'front' if r.name in front_names else ''} |")
    return "\n".join(lines)


def state_bytes(model):
    buf = io.BytesIO()
    torch.save(model.state_dict(), buf)
    return len(buf.getvalue())


def torch_predict(model):
    def predict(xn):
        with torch.inference_mode():
            return model(torch.from_numpy(xn)).numpy()
    return predict


def export_onnx(model, path, example):
    with open(os.devnull, "w", encoding="utf-8") as dn, contextlib.redirect_stdout(dn), contextlib.redirect_stderr(dn):
        torch.onnx.export(model, (torch.from_numpy(example),), str(path), input_names=["x"], output_names=["logits"],
                          external_data=False, dynamic_axes={"x": {0: "batch"}, "logits": {0: "batch"}})
    return path


def optimise_and_report(model, X, y, clock=time.perf_counter, repeat=10):
    """Four candidates (fp32, int8, pruned50, onnx): measure each, compute the Pareto front, return (rows, markdown)."""
    X = np.ascontiguousarray(X, dtype=np.float32)
    batch = X[:32]

    def row(name, predict, size_bytes):
        acc = float((predict(X).argmax(1) == y).mean())
        t = bench(predict, batch, warmup=2, repeat=repeat, clock=clock)
        return Row(name, size_bytes / 1024, acc, t["p50"], t["p95"])

    model = model.eval()
    rows = [row("fp32", torch_predict(model), state_bytes(model))]

    q = quantize_dynamic(model, {nn.Linear}, dtype=torch.qint8)
    rows.append(row("int8", torch_predict(q), state_bytes(q)))

    pruned = copy.deepcopy(model)
    with torch.no_grad():
        for layer in pruned:
            if isinstance(layer, nn.Linear):
                layer.weight.copy_(torch.from_numpy(prune_by_magnitude(layer.weight.numpy(), 0.5)))
    rows.append(row("pruned50", torch_predict(pruned), state_bytes(pruned)))

    with tempfile.TemporaryDirectory() as tmp:
        path = export_onnx(model, os.path.join(tmp, "m.onnx"), batch[:1])
        sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
        predict = lambda xn: sess.run(None, {"x": xn})[0]
        rows.append(row("onnx", predict, os.path.getsize(path)))

    front = pareto_front(rows)
    return rows, to_markdown(rows, front)
```

## Complexity

Dominated by one export (about 2-4 s on a CPU) and a few dozen forward passes. The Pareto front is `O(k^2)` for `k = 4` candidates.

## Another way

Add candidates (float16, an ONNX int8 file from `onnxruntime.quantization`, structured pruning with `prune_neurons`, a smaller
architecture trained from scratch) as more `row(...)` lines, and use `choose(rows, min_acc, max_p95_ms, max_size_kb)` to pick one under the
constraints of the product. Report the result with the **measurement protocol** (machine, threads, batch, repeats).
