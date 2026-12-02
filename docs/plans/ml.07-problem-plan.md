# Problem plan: ml.07 Model optimisation and deployment (20 problems)

Rules: [README.md](README.md), table format of [dsa.07-problem-plan.md](dsa.07-problem-plan.md), **ml track notes M1–M5 in
[ml.01-problem-plan.md](ml.01-problem-plan.md)**. Function style. Ids `ml.07.p001`…`p020`.
**Mix:** 7 drill, 7 applied, 4 deep, 2 challenge. **Kinds:** 14 code, 4 trace, 2 explain.
**assessment:** explain = p011, trace = p006, fix = p015, build = p020.
**★ core set (8):** p2, p5, p6, p10, p11, p14, p15, p20.

## Testing notes

- torch + onnx + onnxruntime (VmPeak 827 MB with an optimiser, M1). No sklearn. Digits from `fixtures/digits.npz` (M3) when a trained
  model is needed; most problems use NumPy arrays or a tiny untrained model.
- Measured in this session: legacy export `torch.onnx.export(model, (x,), buf, input_names=["x"], output_names=["y"],
  dynamic_axes={"x": {0: "n"}}, dynamo=False)` + `onnxruntime.InferenceSession(buf.getvalue())` + `quantize_dynamic` on Linear layers:
  2.8 s, 293 MB RSS. **Without `dynamic_axes`, a batch of 3 fails:** `INVALID_ARGUMENT : Got invalid dimensions for input: x for the
  following indices index: 0 Got: 3 Expected: 1` — the exact message for p15.
- Latency is never asserted in milliseconds. `bench` takes an injected clock (p3), and real-timing tests compare ratios with wide margins.
- File sizes: `state_bytes(model)` = length of `torch.save(state_dict)` into a `BytesIO`; compare ratios (int8 ≥ 3× smaller), not exact bytes.
- Reuse the kit's names (Ch. 9.2): `Row`, `bench`, `quantise_symmetric`, `dequantise`, `prune_by_magnitude`, `sparsity`, `dominates`,
  `pareto_front`, `choose`; and `count_params`, `count_macs`, `quant_affine`, `quant_rows`, `RoundSTE`, `QATLinear`, `prune_neurons`,
  `export_onnx`, `onnx_predict`, `WithScaling`, `simulate`, `MicroBatcher`.

## A. Budgets and honest measurement (Ch. 1–2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Back-of-envelope budget | drill | trace | `⚠ HAND-TRACE` for an MLP 64 → 1024 → 10: parameters, fp32 bytes, int8 bytes, multiply-accumulates per example; print each | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 2 | Count parameters and MACs | drill | code | `count_params(model)` and `count_macs(model, input_shape)` for Linear and Conv2d stacks; equal the formulas; bias counted in params, not MACs | edge case to add: add a case with bias=False or a single layer | accept a list of layer sizes or a built module and give the same count |
| 3 | A fair benchmark | applied | code | `bench(fn, x, warmup, repeat, clock)` → mean, p50, p95 in ms; warm-up calls are not timed; with a fake clock the percentiles are exact (nearest-rank) | fake clock makes it deterministic (good); p50 < 1000 ms check is loose: assert exact percentile of scripted timings; edge case to add: add a warm-up run that must be excluded | accept median or mean if stated |
| 4 | Latency is not throughput | drill | explain | batching raises throughput and raises per-request latency; which one a user feels; checklist of 3 points | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## B. Quantisation (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 5 | Symmetric int8 quantisation | drill | code | `quantise_symmetric(values, bits)` → (int array, scale) and `dequantise`; max error ≤ scale / 2; 0 maps to 0; an all-zero array does not divide by zero; input not modified | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add an all-zero tensor and a single outlier | accept per-tensor or per-channel if stated |
| 6 | Rounding by hand | drill | trace | `assessment = "trace"`; `⚠ HAND-TRACE` values [-1.0, 0.3, 0.5, 2.54], 8 bits: the scale (2.54 / 127), each integer and each dequantised value (`:.4f`) | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 7 | Affine quantisation by hand | applied | trace | `⚠ HAND-TRACE` values [0.0, 0.5, 1.0, 3.0] with a zero point (uint8): scale, zero point, integers, dequantised values; then why affine wins for non-negative data | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 8 | Fake quantisation with a straight-through estimator | deep | code | `RoundSTE`: forward rounds, backward passes the gradient unchanged (grad of `RoundSTE.apply(x).sum()` is all ones); `QATLinear` forward equals a matmul with the fake-quantised weight | edge case to add: add a gradient check at the clipping edge | accept autograd.Function or detach trick; offer an optional harder variant |
| 9 | PyTorch dynamic quantisation | applied | code | `quantise_model(model)` with `quantize_dynamic` on Linear; `state_bytes` ≥ 3× smaller; outputs within 0.1 of the float model on 100 inputs | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add a check that Linear modules were really replaced | accept either torch.ao.quantization API and say it may move to torchao; accept either quantisation API if both pass; seeded checks pin one init, so assert properties over 3 seeds |

## C. Pruning and distillation (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 10 | Magnitude pruning | drill | code | `prune_by_magnitude(weights, fraction)` zeroes exactly `round(fraction · n)` smallest-magnitude weights (ties by index, as in the kit); `sparsity`; input not modified | 1 assert message(s) under 30 chars do not name the mistake; 8 exact == checks on floats or lists; edge case to add: add sparsity 0 and 1 | accept global or per-layer threshold if stated; exact comparisons pin one float order; use approx |
| 11 | Why zeros do not shrink the file | deep | explain | `assessment = "explain"`; dense storage keeps zeros; dense matmul does not skip them; structured pruning and smaller architectures do; checklist of 4 points | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |
| 12 | Remove whole neurons | applied | code | `prune_neurons(model, keep)` builds smaller Linear layers keeping the neurons with the largest weight norms; `keep = all` gives identical outputs; parameter count falls as computed | edge case to add: add the next layer input slice check | accept any ranking norm if stated; seeded checks pin one init, so assert properties over 3 seeds |
| 13 | A distillation loss | applied | code | `kd_loss(student_logits, teacher_logits, y, T, alpha)`; `alpha = 1` equals cross-entropy; the soft term is multiplied by T²; gradients finite and checked by `gradcheck` (float64) | edge case to add: add temperature 1 against plain cross-entropy | accept KL or soft cross-entropy |

## D. ONNX and ONNX Runtime (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 14 | Export and verify | applied | code | `export_onnx(model, path, example, dynamic_batch=True)` and `onnx_predict(path)`; outputs equal PyTorch (allclose 1e-5) for batch 1 and 7 | edge case to add: add a different batch size at inference | accept dynamic_axes or separate export; seeded checks pin one init, so assert properties over 3 seeds |
| 15 | Fix the fixed-batch export | applied | code | `assessment = "fix"`; the given export has no `dynamic_axes`, so a batch of 3 fails with "Got invalid dimensions for input"; fix it; the test runs batches 1, 3 and 64 | edge case to add: add a different batch size at inference | accept dynamic_axes or separate export; seeded checks pin one init, so assert properties over 3 seeds |
| 16 | The preprocessing contract | deep | code | `WithScaling(model, mean, std)` puts normalisation inside the graph; the exported model on raw pixel values equals the PyTorch pipeline that normalises outside | edge case to add: add a mismatched dtype case | accept an explicit spec dict or a function pair; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |

## E. Batching and serving (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 17 | A batching simulator | challenge | code | `simulate(arrivals, cost, max_batch, max_wait)` → per-request latency; `max_batch = 1` is a plain FIFO queue; a 6-request schedule `⚠ HAND-TRACE`d in the test | 1 assert message(s) under 30 chars do not name the mistake; 6 exact == checks on floats or lists; edge case to add: add two requests at the same instant; only 3 hints for a challenge: add a staged ladder | accept event or tick based simulation; exact comparisons pin one float order; use approx; offer an optional harder variant |
| 18 | Trace a micro-batcher | deep | trace | `⚠ HAND-TRACE` 5 arrivals, cost(b) = 2 + b ms, `max_batch = 3`, `max_wait = 1` ms: which requests go in each batch and each latency | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |

## F. Choosing (Ch. 7–8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 19 | The Pareto front | drill | code | `dominates(a, b, acc_tol)`, `pareto_front(rows, acc_tol)`, `choose(rows, min_acc, max_size_kb, minimise)`; `None` when nothing fits; equal rows do not dominate each other | 1 assert message(s) under 30 chars do not name the mistake; 6 exact == checks on floats or lists; edge case to add: add duplicate points and a single point | accept any sorting approach; exact comparisons pin one float order; use approx |

## G. Project: optimise a model and report the trade-off (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 20 | Build: the optimisation kit and report | challenge | code | `assessment = "build"`; `optimise_and_report(model, X, y, clock)` builds rows for fp32, int8 (dynamic), 50% pruned and ONNX; returns the rows and a Markdown table marking the Pareto front; tests with a tiny trained digits model: every candidate present, accuracy within 0.05 of fp32 for int8, sizes in the right order, front computed by `pareto_front`; ≤ 20 s | timing recorded inside the test run: gate only on the measured ratios the statement names; edge case to add: add a failing accuracy-drop gate; only 3 hints for a challenge: add a staged ladder | accept any combination of techniques that meets the gates; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |

## Module summary

- No bare asserts; p020 times work inside the test (fragile) and p003 p50 < 1000 ms is loose even though the clock is faked.
- Traces p001, p006, p007, p018 verified by running (all matched).
- p004 and p011 explain problems have 6 to 7 hints but no scored rubric; p015 (fix) has only 4 tests.
- Flexibility (not verified by reading): check whether p005 and p008 accept both per-tensor and per-channel quantisation.
- Review depth: AST scan plus skim.

## Counts check

Tiers: drill 1, 2, 4, 5, 6, 10, 19 = 7; applied 3, 7, 9, 12, 13, 14, 15 = 7; deep 8, 11, 16, 18 = 4; challenge 17, 20 = 2. Total 20.
Trace (4): 1, 6, 7, 18. Explain (2): 4, 11. Code: 14. One of each assessment: 11, 6, 15, 20.

## Risks and open questions

- `torch.onnx.export(..., dynamo=False)`: the legacy exporter may be removed in a future torch; the chapter uses `export_onnx` with the
  dynamo exporter (needs onnxscript, installed). Write p14/p15 with whatever the chapter's `export_onnx` uses and re-check the error text for p15.
- `torch.ao.quantization.quantize_dynamic` is marked for migration to torchao in newer torch; it works today (measured). Note it in `mistakes.md`.
- p17/p18 hand traces: state exactly when a batch starts (at `max_wait` after the first request, or when full, whichever first) and
  whether a request arriving at the same instant joins the batch.
