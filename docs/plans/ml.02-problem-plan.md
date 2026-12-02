# Problem plan: ml.02 PyTorch (40 problems)

Rules: [README.md](README.md), table format of [dsa.07-problem-plan.md](dsa.07-problem-plan.md), **ml track notes M1–M5 in
[ml.01-problem-plan.md](ml.01-problem-plan.md)**. Function style. Ids `ml.02.p001`…`p040`.
**Mix:** 15 drill, 14 applied, 8 deep, 3 challenge. **Kinds:** 30 code, 7 trace, 3 explain.
**assessment:** explain = p034, trace = p037, fix = p033, build = p040.
**★ core set (16):** p1, p8, p10, p13, p15, p21, p22, p25, p26, p31, p32, p33, p34, p36, p37, p40.

## Testing notes

- torch only (+ NumPy). **No sklearn, pandas or scipy in any test or solution** (M1: torch + sklearn + an optimiser exceeds the cap).
  Accuracy, confusion matrix and recall are computed in torch. Images: `fixtures/digits.npz` loaded by the test (M3).
- `conftest.py` per M2; `torch.manual_seed` and `torch.set_num_threads(1)` in a fixture.
- Measured: small CNN, 200 steps, ~0.7 s per seed, test accuracy 0.91–0.95 on 3 seeds (M4). Training tests use ≤ 300 steps.
- Exact-resume test (p26) compares with `torch.equal`; it is exact on CPU with one thread and the same data order (seeded `Generator`).
  If it ever flakes on another CPU, relax to `allclose(atol=1e-6)` and say so in the message.
- Reuse the chapter's names: `MLP(sizes, dropout)`, `DigitImages`, `pad_collate`, `run_epoch`, `fit`, `seed_everything`,
  `conv2d_naive`, `SmallCNN`, `diagnose`, `Config`, `train_model`, `evaluate`, `save_artifact`, `Predictor`.

## A. Tensors (Ch. 1)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | From uint8 pixels to a float batch ✅ | drill | code | `to_batch(X_uint8)` → float32 `(N, 1, 8, 8)` scaled to [0, 1]; dtype and shape messages; the input array is not modified | edge case to add: add an all-255 and an all-0 image | accept float32 or float64 output if the values are right |
| 2 | Views, copies and `contiguous` ✅ | drill | trace | `⚠ HAND-TRACE` `view`, `reshape`, `t()`, `clone()` and an in-place `add_`; print `.tolist()` and `is_contiguous()` | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 3 | Broadcasting without loops ✅ | drill | code | `standardise(x, dim)` with `keepdim`; `pairwise_sq_dists(a, b)` equals a double loop on small inputs | edge case to add: add a shape that must fail to broadcast | accept either explicit reshape or None-indexing |
| 4 | The NumPy bridge shares memory ✅ | applied | trace | `⚠ HAND-TRACE` `torch.from_numpy` vs `torch.tensor` after changing the array; print both `.tolist()` | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |

## B. Autograd (Ch. 2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 5 | Gradients accumulate ✅ | drill | trace | `⚠ HAND-TRACE` two `backward()` calls without zeroing; print `w.grad` after each and after `grad = None` | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 6 | Let autograd do ml.01's work ✅ | drill | code | `grads(params, X, y)` for the ml.01 2-layer net via autograd; equals the hand formula given in the test | edge case to add: add a leaf with requires_grad=False | accept torch.autograd.grad or .backward(); seeded checks pin one init, so assert properties over 3 seeds |
| 7 | `no_grad` for a moving average ✅ | applied | code | `ema_update(target, online, tau)` under `torch.no_grad()`; target values right; no graph on target; online grads untouched | edge case to add: add a check that the tracked tensor is unchanged outside the block | accept torch.no_grad or detach-based updates; seeded checks pin one init, so assert properties over 3 seeds |
| 8 | A custom `autograd.Function` ✅ | deep | code | `ClampSTE` (forward clamps, backward passes the gradient inside the range, 0 outside); `gradcheck` on float64 points away from the edges | 7 exact == checks on floats or lists; edge case to add: add a leaf with requires_grad=False | accept torch.autograd.grad or .backward(); seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |
| 9 | Things autograd cannot see ✅ | deep | explain | `.item()`, NumPy round-trips, in-place on a leaf, `detach`; checklist of 4 cases with what breaks | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## C. `nn.Module` (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 10 | An MLP module ✅ | drill | code | `MLP(sizes, dropout)`; parameter count; output shape; layers registered (a plain Python list hides parameters: the count catches it) | edge case to add: add a depth-zero (single Linear) case | accept nn.Sequential or a custom forward; seeded checks pin one init, so assert properties over 3 seeds |
| 11 | Parameters and buffers ✅ | applied | code | a `RunningMean` module with `register_buffer`; buffer in `state_dict`, not in `parameters()`; updates only in train mode | edge case to add: add a case with bias=False or a single layer | accept a list of layer sizes or a built module and give the same count |
| 12 | `train()` and `eval()` ✅ | drill | trace | `⚠ HAND-TRACE` `.training` of each submodule after `model.eval()` then `model.head.train()`; whether two eval forwards are equal | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 13 | Loss conventions ✅ | applied | code | `loss_for(task, logits, target)`: CrossEntropy on raw logits with long targets, BCEWithLogits with float targets of the same shape; raises on `(N, 1)` vs `(N,)` instead of broadcasting | edge case to add: add a reduction=none case | accept built-in losses or hand-written ones; seeded checks pin one init, so assert properties over 3 seeds |
| 14 | Forward hooks ✅ | applied | code | `activation_stats(model, x)` → {layer name: (mean, std)} via hooks; all hooks removed afterwards (`_forward_hooks` empty) | edge case to add: add a check that the hook can be removed | accept forward hook or wrapping the module; seeded checks pin one init, so assert properties over 3 seeds |

## D. Data (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 15 | A `Dataset` with a transform ✅ | drill | code | `DigitImages(X, y, augment, seed)`: `len`, item shapes and dtypes, augmentation only when asked, same seed same item | edge case to add: add an empty dataset and an out-of-range index | accept a map-style Dataset subclass or any object with __len__ and __getitem__ |
| 16 | Reproducible shuffling ✅ | applied | code | `make_loader(ds, batch, seed)` with a `torch.Generator`; same seed same order, different seed different; last batch size; `drop_last` | edge case to add: add a different-seed case that must differ | accept a torch.Generator or a manual permutation; seeded checks pin one init, so assert properties over 3 seeds |
| 17 | `collate_fn` for sequences ✅ | applied | code | `pad_collate(batch)` → padded tensor, lengths, labels; pad value 0; lengths unsorted kept in order | 1 assert message(s) under 30 chars do not name the mistake; only 3 test functions; 7 exact == checks on floats or lists; edge case to add: add an empty batch of one and a max-length tie | accept padded tensor plus lengths or a mask; seeded checks pin one init, so assert properties over 3 seeds |
| 18 | Sampling for imbalance ✅ | deep | code | weights for `WeightedRandomSampler` from labels; over 2,000 draws the positive share is 0.5 ± 0.05 when the data have 10% | edge case to add: add a class with zero examples | accept weighted sampler or class-weighted loss if the test measures the effect; offer an optional harder variant |

## E. Optimisers, schedulers, clipping (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 19 | Learning rate per step ✅ | drill | trace | `⚠ HAND-TRACE` `StepLR(step_size=2, gamma=0.5)` for 6 steps, `optimizer.step()` before `scheduler.step()`; print the lr (`:.4f`) | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 20 | Clip, then step ✅ | applied | code | `clip_and_step(model, opt, max_norm)` returns the pre-clip norm; total norm after ≤ max_norm (+1e-6); no clip when below | only 3 test functions; edge case to add: add a norm-below-threshold case where grads must stay unchanged | accept clip_grad_norm_ or a manual rescale; seeded checks pin one init, so assert properties over 3 seeds |

## F. The training loop (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 21 | The loop from memory ✅ | applied | code | `run_epoch(model, loader, loss_fn, optimizer=None)` → (mean loss, accuracy) weighted by batch size; evaluation runs in eval mode with no grad; checked on a fixed model with hand-computable loss | edge case to add: add a check that zero_grad is called each step | accept any optimiser that reaches the loss target; seeded checks pin one init, so assert properties over 3 seeds |
| 22 | `fit` with early stopping ✅ | deep | code | restores the best weights (equal to a deep copy saved at the best epoch); digits accuracy ≥ 0.80 on 3 seeds within 300 steps | 1 assert message(s) under 30 chars do not name the mistake; only 3 test functions; edge case to add: add a case where the best epoch is the last one | accept patience counted from best or from last improvement if stated; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |
| 23 | Gradient accumulation ✅ | deep | code | k micro-batches give the same gradient as one big batch (float64, `allclose` 1e-10); the message names the missing `/ k` | edge case to add: add steps=1 equal to plain training | accept scaling the loss or the gradients; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |
| 24 | Evaluation beyond accuracy ✅ | drill | code | `confusion(pred, y, n)` and per-class recall in torch; equals a Python loop; a class never predicted gives recall 0, not `nan` | only 3 test functions; edge case to add: add a class never predicted (precision undefined) | accept manual metrics or a tiny helper; macro and micro as a bonus; seeded checks pin one init, so assert properties over 3 seeds |

## G. Saving and resuming (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 25 | Save the state, not the object ✅ | drill | code | `save(model, path)` / `load(path, sizes)` with `state_dict` in `tmp_path`; same predictions; wrong architecture raises with a clear message | edge case to add: add loading into a model of the wrong shape | accept state_dict or full checkpoint dict; seeded checks pin one init, so assert properties over 3 seeds |
| 26 | Resume exactly ✅ | challenge | code | checkpoint model, optimiser, scheduler and generator state at epoch 3; resume to epoch 6 gives weights `torch.equal` to an uninterrupted run | only 3 test functions; edge case to add: add resume at an epoch boundary and mid-epoch; only 3 hints for a challenge: add a staged ladder | accept saving RNG state via any route; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |

## H. Devices, speed, reproducibility (Ch. 8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 27 | Device-agnostic helpers ✅ | drill | code | `to_device(obj, device)` recursively for tensors in dict/list/tuple (non-tensors untouched); `pick_device()` with `torch.cuda.is_available` monkeypatched returns `"cuda"`/`"cpu"` | edge case to add: add a cpu-only assertion and an explicit device string | accept str or torch.device |
| 28 | Never loop over examples ✅ | applied | code | `batch_predict(model, X)` equals per-row predictions and runs 10,000 rows in < 0.5 s; the starter loops | perf_counter loop-versus-vector speed ratio can flake: assert op count or a generous 3x factor; only 3 test functions; edge case to add: add a larger size so the loop version is clearly slower | accept any vectorised formulation: test the result and a loose speed ratio only; accept any vectorised formulation; seeded checks pin one init, so assert properties over 3 seeds |
| 29 | `seed_everything` ✅ | drill | code | same seed → identical init and identical first batch; different seeds differ | edge case to add: add a repeat-run equality check on python, numpy and torch | accept extra seeded libs as a bonus; seeded checks pin one init, so assert properties over 3 seeds |

## I. Convolutional networks (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 30 | Shapes through a CNN ✅ | drill | trace | `⚠ HAND-TRACE` 1×8×8 input through conv3 pad1 → pool2 → conv3 → pool2 → flatten; print each shape | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 31 | A convolution by hand ✅ | applied | code | `conv2d_naive(img, kernel)` equals `F.conv2d` (cross-correlation, kernel not flipped); padding 0 | only 3 test functions; edge case to add: add stride 2 and padding 1 together | accept loops, unfold or F.conv2d as the referee; seeded checks pin one init, so assert properties over 3 seeds |
| 32 | `SmallCNN` on the digits ✅ | applied | code | `SmallCNN(channels, n_classes, dropout)`; trained by the test with its own loop; accuracy ≥ 0.80 on 3 seeds; parameter count below a stated budget | 30 s wall-clock cap and 0.80 accuracy pinned: confirm margin on slow CPUs, 3 seeds; edge case to add: add a second seed to check the accuracy margin | accept any architecture under the parameter budget; seeded checks pin one init, so assert properties over 3 seeds |

## J. Debugging training (Ch. 10)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 33 | Fix the training loop ✅ | applied | code | `assessment = "fix"`; the given loop never calls `optimizer.zero_grad()`; the test records each step's gradient with a hook and compares it with a fresh backward on the same batch; plus accuracy ≥ 0.80 | only 3 test functions; edge case to add: add a second seed and a check that the loss really decreases | accept any optimiser, width or epoch count that reaches the accuracy threshold; seeded checks pin one init, so assert properties over 3 seeds |
| 34 | Symptom to bug ✅ | deep | explain | `assessment = "explain"`; six training stories in words (loss `nan`, stuck at ln 10, train ≫ val, oscillating per batch, early layers frozen, slow and worse) → the bug and the check that finds it; checklist from Ch. 10.2 | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |
| 35 | A pre-flight check ✅ | challenge | code | `preflight(model, loader, n_classes)` → list of flags (initial loss far from ln C, parameters without grad, unnormalised inputs, labels out of range, single-class batches); 5 broken setups each raise exactly their flag | edge case to add: add a check that fails on NaN input; only 3 hints for a challenge: add a staged ladder | accept returning a report dict or raising; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |
| 36 | Overfit one batch ✅ | drill | code | `can_overfit(model, xb, yb, steps)` → True when the loss falls below 0.05; a model with `.detach()` inside returns False | edge case to add: add a second seed | accept any model size that memorises the batch; seeded checks pin one init, so assert properties over 3 seeds |
| 37 | Which parameters got a gradient? ✅ | deep | trace | `assessment = "trace"`; `⚠ HAND-TRACE` a model with `.detach()` after layer 2 and a frozen bias; print each parameter name and whether `.grad is None` | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 38 | Unnormalised inputs ✅ | deep | explain | why ×50 inputs give a huge initial loss and unstable steps; what normalising with training statistics fixes; checklist of 3 points | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## K. Project: an image classifier end to end (Ch. 11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 39 | The deployable artefact ✅ | applied | code | `save_artifact(model, cfg, mean, std, path)`; `Predictor.load(path).predict(uint8 images)` applies the same normalisation; predictions equal the in-memory model | edge case to add: add a load-from-file round trip in a fresh interpreter | accept torchscript or state_dict plus config; seeded checks pin one init, so assert properties over 3 seeds |
| 40 | Build: image classifier end to end ✅ | challenge | code | `assessment = "build"`; `train_model(cfg, data)`, `evaluate`, `Predictor`; tests from Ch. 11.3: output shape, every parameter gets a gradient, initial loss ≈ ln 10, overfit one batch, eval deterministic, batched = single, seeds, splits disjoint and normalisation from training data only; accuracy ≥ 0.85 | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add a held-out-shape failure test; only 3 hints for a challenge: add a staged ladder | accept any architecture that reaches the target; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |

## Module summary

- Wall-clock assertions in p028 (loop vs vector speed) and p032 (30 s cap) can flake on slow laptops; fix first.
- Eight code problems (p017, p020, p022, p024, p026, p028, p031, p033) have only 3 tests; add edge cases (empty input, batch of one, wrong shape).
- Explain problems p009, p034, p038 have only 2 hints and no scored rubric; the torch-based traces (p002, p004, p005, p012, p019, p030, p037) were not re-run by me and should be regenerated once.
- About 24 tests depend on seeded init; assert properties over several seeds to allow alternative valid implementations.
- Review depth: AST scan plus skim; no torch tests were run.

## Counts check

Tiers: drill 1, 2, 3, 5, 6, 10, 12, 15, 19, 24, 25, 27, 29, 30, 36 = 15; applied 4, 7, 11, 13, 14, 16, 17, 20, 21, 28, 31, 32, 33, 39 = 14;
deep 8, 9, 18, 22, 23, 34, 37, 38 = 8; challenge 26, 35, 40 = 3. Total 40.
Trace (7): 2, 4, 5, 12, 19, 30, 37. Explain (3): 9, 34, 38. Code: 30. Fewer explain than the usual 5 because the debugging outcome is
tested better by code (p33, p35, p36); add p27 as an explain variant ("why `.to(device)` returns a new tensor for tensors but not modules") if wanted.

## Risks and open questions

- p40 trains in the test: keep it ≤ 300 steps and one seed for the accuracy check (~1 s), 3 seeds only for the cheap checks.
- p26 exactness depends on deterministic CPU kernels; verify on Windows if possible.
- p28 timing thresholds: use a ratio against the vectorised reference measured in the same test, not an absolute time, if 0.5 s flakes.
