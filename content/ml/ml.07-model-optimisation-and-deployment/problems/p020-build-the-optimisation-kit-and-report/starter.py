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
    """Four candidates, in this order and with these names: "fp32", "int8", "pruned50", "onnx".

    For each: size_kb (the file you would ship), acc (on X, y), p50_ms and p95_ms (bench on X[:32] with the given clock).
    Return (rows, markdown) where markdown = to_markdown(rows, pareto_front(rows)).
    """
    raise NotImplementedError
