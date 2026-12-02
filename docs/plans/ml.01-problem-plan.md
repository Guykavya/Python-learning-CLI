# Problem plan: ml.01 Deep learning fundamentals (40 problems)

Rules: [README.md](README.md) (shared rules R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style (`from solution import f`). Ids `ml.01.p001`…`p040`, folder `pNNN-slug`.
**Mix:** 14 drill, 14 applied, 9 deep, 3 challenge. **Kinds:** 28 code, 8 trace, 4 explain.
**assessment:** explain = p022, trace = p018, fix = p021, build = p040.
**★ core set (write first, 16):** p1, p5, p6, p9, p10, p13, p18, p19, p20, p21, p22, p23, p29, p33, p35, p40.

## Track notes for every ml plan (measured 2026-11-18 under the runner's limits)

These apply to ml.01–ml.07; each later plan points here. Measured with the course venv (Python 3.14, torch 2.x CPU),
`ulimit -v 1048576`, `MALLOC_ARENA_MAX=2 OMP_NUM_THREADS=2` (the runner's settings).

- **M1. torch and the 1 GiB address-space cap.** The cap limits *virtual* memory (VmPeak), not RSS. Measured VmPeak:
  `import torch` 626 MB; torch + creating any optimiser (`Adam`/`SGD` lazily import `torch._dynamo` → `sympy`) 721 MB;
  + onnxruntime 827 MB; + fastapi TestClient 783 MB; + pandas 974 MB; + scipy 899 MB; + transformers + peft + tiny BERT 994 MB;
  **+ any sklearn import 1.10 GB → MemoryError; + mlflow 1.26 GB → MemoryError; + `datasets` (pyarrow) → "failed to map segment".**
  The error shows at `Adam(...)` or at an unrelated import, which is very confusing for a learner.
  Rule: **a test file that imports torch never imports sklearn, scipy, mlflow, `datasets` or pandas** (and the solution may not either;
  say so in `problem.md`). NumPy is fine. Metrics (accuracy, confusion matrix, F1) are written in torch/NumPy in ml tests.
- **M2. `conftest.py` for every ml problem** (first lines, before any import of numpy):
  `os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")`, `HF_HUB_OFFLINE=1`, `TOKENIZERS_PARALLELISM=false`, `MLFLOW_DISABLE_AGENT_HINT=1`;
  and a fixture calling `torch.set_num_threads(1)` when torch is used. Measured: importing sklearn and then torch fails under the
  runner's env (OpenBLAS sizes its buffers by thread count); the same pytest run passes with this conftest.
- **M3. Digits data without sklearn.** Ship `fixtures/digits.npz` (45 KB: `X` uint8 (1797, 64) values 0–16, `y` uint8), made once with
  `np.loadtxt(<sklearn>/datasets/data/digits.csv.gz, delimiter=",")`. The test loads it with NumPy and passes tensors to the solution (R1).
  Synthetic tensors are the other source. torchvision is not installed.
- **M4. Measured speeds (1 thread):** small CNN (conv 1→8→16, pool, linear) on digits, 200 Adam steps batch 32: ~0.7 s per seed,
  test accuracy 0.947 / 0.907 / 0.917 on seeds 0/1/2 (split 1400/397) → safe threshold **0.80**. Tiny GPT (C=32, 2 heads, 2 layers, T=16)
  overfitting a 64-character text, 300 AdamW steps: ~2.4 s per seed, final loss 0.09 / 0.12 / 0.09 → threshold **0.3**.
- **M5.** Never hard-code a trained loss or accuracy. Check shapes, gradients (finite differences in float64, or
  `torch.autograd.gradcheck` on float64 inputs), loss decrease, "can overfit one batch", thresholds with margin on 3 seeds.

## Testing notes for ml.01

- **NumPy only.** The chapter uses PyTorch only as an optional "referee"; problems never need torch. sklearn is allowed here
  (`make_moons`, `make_circles`, `load_digits`) because torch is not imported (M1).
- Gradients are checked by central finite differences in float64 (`eps=1e-6`, relative error < 1e-6 for exact code,
  < 1e-4 when ReLU kinks are possible: keep test inputs away from 0 for ReLU).
- Reuse the chapter's names: `init_params`, `forward`, `softmax`, `cross_entropy_with_logits`, `numerical_grad`, `Optimizer/SGD/Adam`
  (`step(grads)` updates in place), `MLP(sizes, act, init, seed)`, `Value`, `Tensor`, `unbroadcast`, `Linear/Activation/Dropout/BatchNorm1d/Sequential`.

## A. From a linear model to a network (Ch. 1–2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Forward pass of a 2-layer network | drill | code | `forward(X, params, act)`; a 2×2 example worked by hand in the test; a batch of 5 equals 5 single rows stacked; output shape `(N, out)` | edge case to add: add a batch-size-1 and a no-hidden-layer case | accept any activation passed in as a callable and also a 1-D input row |
| 2 | Why XOR needs a hidden layer | drill | explain | composition of linear maps is linear; a non-linearity bends the boundary; checklist: "linear boundary", "composition", "activation" | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |
| 3 | One neuron by hand | drill | trace | `⚠ HAND-TRACE` w = [0.5, -1], b = 0.25, three input rows; print `z` and `relu(z)` with `:.3f` | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 4 | Count the parameters | drill | code | `n_params(sizes)`; [2, 8, 1] → 33; [784, 128, 10] → 101,770; one-layer list → 0 | edge case to add: add a case with bias=False or a single layer | accept a list of layer sizes or a built module and give the same count |

## B. Activation functions (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 5 | Activations and their derivatives | drill | code | sigmoid, tanh, relu, leaky_relu and `d_*`; each derivative checked by finite differences at 50 points; `sigmoid(±1000)` with `np.errstate(over="raise")` must not raise | edge case to add: add a test at exactly 0 and at large /x/ (overflow) | let the function take scalars, arrays and 2-D input; optionally return derivative in float32 |
| 6 | Stable softmax | drill | code | rows sum to 1; `[1000, 1001]` gives no `nan`; adding a constant to a row changes nothing; works on 1-D and 2-D | edge case to add: add a 3-D input and a row of -inf or 1e4 values | accept an axis argument and both loop and vectorised versions |
| 7 | Saturation in numbers | applied | trace | `⚠ HAND-TRACE` sigmoid derivative at z = 0, 2, 5, 10 (`:.4f`) and the product through 5 layers at z = 2 (`:.2e`) | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 8 | Find the dead ReLU units | applied | code | `dead_units(H)` = fraction of hidden units that are 0 on every row; a layer with bias −10 gives 1.0; message: "a unit is dead only if it is zero for EVERY example" | add an empty-input or batch-of-one edge case and name the mistake it catches | add a second input shape and accept any valid loop or vectorised solution |

## C. Loss functions (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 9 | Cross-entropy from logits | drill | code | mean loss via log-sum-exp; logits of 1e3 give a finite number; equals `-log(softmax)[y]` on small inputs | edge case to add: add a one-hot-target case and a confident-wrong case with huge logits | accept integer labels or one-hot targets and reduction mean or sum |
| 10 | The gradient is softmax minus one-hot | applied | code | `ce_grad(z, y)` = (softmax − one_hot) / N; finite differences on every entry; message names the missing `/ N` | edge case to add: add a 3-D input and a row of -inf or 1e4 values | accept an axis argument and both loop and vectorised versions |
| 11 | The initial loss tells you something | drill | trace | `⚠ HAND-TRACE` loss with all-zero logits for 2, 10 and 100 classes (`ln C`, `:.3f`), and with one confident wrong logit | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 12 | Huber against MSE on an outlier | applied | code | `huber(pred, y, delta)` and its gradient; with one outlier of 100 the Huber gradient is bounded by `delta / N`, the MSE one is not | edge case to add: add a case exactly at the delta boundary | accept any delta and also a vectorised and a loop version |

## D. Optimisers and schedules (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 13 | SGD with momentum | drill | code | the chapter's `Optimizer` interface (`step(grads)` updates arrays in place); 3 steps on f(w) = w² worked by hand; `momentum=0` equals plain SGD; the same array objects are updated (no rebinding) | edge case to add: add a zero-momentum case that must equal plain SGD | accept velocity stored in a dict or in the optimiser object; Nesterov as a bonus |
| 14 | Two Adam steps by hand | applied | trace | `⚠ HAND-TRACE` w = 1, gradients 0.5 then 0.25, lr = 0.1, default betas: print m, v, m̂, v̂, w after each step (`:.5f`); first step ≈ lr | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 15 | Adam from scratch | deep | code | `Adam(params, lr, betas, eps, weight_decay)` (decoupled decay) equals a slow dict-based version in the test over 50 steps on 3 arrays (tolerance 1e-12) | edge case to add: add a bias-correction check at step 1 against a hand value | accept step(grads) in place or returned new params; amsgrad as a bonus; offer an optional harder variant |
| 16 | Learning-rate schedules | drill | code | `step_decay`, `cosine`, `warmup_cosine`; values at t = 0, warm−1, warm, T; non-increasing after warm-up | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add boundary steps (first, last, exactly at a milestone) | accept a function of step or a class with a step() method; a cosine variant as a bonus |
| 17 | Batch size and noise | deep | explain | why small batches give noisy steps; what that noise can buy; why the learning rate moves with batch size; checklist of 4 points | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## E. Backpropagation (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 18 | Backpropagate a 2-2-1 network by hand | applied | trace | `assessment = "trace"`; `⚠ HAND-TRACE` given weights (different from Ch. 6.2), one input, tanh hidden, squared error: print every forward value and dL/dW2, dL/db2, dL/dW1, dL/db1 (`:.4f`); the code printing them is in `problem.md` | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 19 | A gradient checker | drill | code | `grad_check(f, params, eps)` → max relative error; catches a planted wrong gradient (> 1e-3), passes a right one (< 1e-6); every param array is unchanged afterwards | edge case to add: add a case where the checker must flag a wrong gradient | accept any scalar function and any eps; report max relative error either way |
| 20 | Backward for an MLP | deep | code | `MLP.backward(dlogits)` for relu and tanh; finite differences on every parameter (rel. error < 1e-6, float64); grad shapes equal param shapes | edge case to add: use a ReLU kink-free input and add a 1-hidden-unit net | accept caching in forward or recomputation in backward; offer an optional harder variant |
| 21 | Fix the bias gradient | applied | code | `assessment = "fix"`; given backward averages the bias gradient over the batch although the loss is already divided by N (`db = dout.mean(0)`); training "works" but slowly; the gradient check fails with a factor of N; message points at it | add an empty-input or batch-of-one edge case and name the mistake it catches | add a second input shape and accept any valid loop or vectorised solution |
| 22 | Why backpropagation and not numerical gradients | deep | explain | `assessment = "explain"`; cost of backprop ≈ a small multiple of one forward pass, numerical gradients 2P forward passes; why we still keep the numerical check; checklist: "chain rule", "reuse", "2P passes", "gradient check" | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## F. A tiny autograd engine (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 23 | `Value`: add, mul, backward | drill | code | topological order; `a*a` gives grad 2a (gradients accumulate with `+=`); a node used in two branches | line 28 asserts f.data == 16.0 with no message: add one naming the broken add or mul rule; edge case to add: add a node reused twice (gradient must add up) | accept different operator-overload structure; extra ops (exp, tanh) as a bonus |
| 24 | More operations for `Value` | applied | code | pow, tanh, exp, log, relu; sub, div, neg built from existing ops; `2 + v`, `2 * v` work; 10 expressions checked by finite differences | edge case to add: add a node reused twice (gradient must add up) | accept different operator-overload structure; extra ops (exp, tanh) as a bonus |
| 25 | The order of backward | applied | trace | `⚠ HAND-TRACE` for `e = (a*b + c) * a` with labels, print the order backward visits the nodes and every grad | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 26 | `unbroadcast` | deep | code | sums over broadcast axes: (4,3)→(3,), (4,3)→(1,3), (4,3)→(), (2,1,3)→(1,3); checked inside the Tensor engine by finite differences | only 3 test functions; edge case to add: add a scalar and a (1,n) to (m,n) case | accept sum over axes by loop or by keepdims; offer an optional harder variant |
| 27 | A NumPy `Tensor` with matmul | deep | code | `__matmul__`, `relu`, `sum`, fused `cross_entropy` backward; gradients equal the hand-written `MLP` of p20 on the same weights | edge case to add: add a matmul with a 1-D operand | accept different internal layouts as long as .data and .grad behave; offer an optional harder variant |
| 28 | Overwrite instead of accumulate | deep | trace | `⚠ HAND-TRACE` print `x.grad` for `y = x*x + x` with a backward that writes `=` instead of `+=`, then with the fix | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |

## G. Training, initialisation, regularisation, batch norm (Ch. 8–11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 29 | A training loop on two moons | applied | code | `train(net, X, y, Xv, yv, ...)` returns a history; `make_moons(noise=0.2)`: validation accuracy ≥ 0.90 on 3 seeds, beats the majority baseline, loss falls in the first 20 epochs | sklearn make_moons needed (fine without torch): freeze a small fixture instead so the test works if sklearn is missing; edge case to add: add a second seed and a check that the loss really decreases | accept any optimiser, width or epoch count that reaches the accuracy threshold |
| 30 | Xavier and He initialisation | drill | code | `init_weight(fan_in, fan_out, rule, rng)`; std within 5% of the formula on a 1000×1000 matrix; activations through 20 ReLU layers stay within [0.5, 2]× with He and collapse with std 0.01 | edge case to add: add a check on the std for a non-square layer | accept uniform or normal sampling that matches the variance |
| 31 | Variance through three layers | applied | trace | `⚠ HAND-TRACE` formula only (no randomness): output variance after each of 3 layers given fan-in, weight std and activation gain (`:.3f`) | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 32 | Weight decay is not L2 in Adam | deep | code | `adam_first_step(w, g, lr, wd_decoupled)` against L2 added to the gradient; two hand-computed cases where they differ | edge case to add: add a bias-correction check at step 1 against a hand value | accept step(grads) in place or returned new params; amsgrad as a bonus; offer an optional harder variant |
| 33 | Inverted dropout | applied | code | train mode keeps the mean (over 10⁵ values, ±1%); backward uses the same mask; eval mode is the identity; p = 0 is the identity | edge case to add: add p=0 and eval-mode cases | accept any RNG draw as long as mean and scale are preserved |
| 34 | Early stopping with the best weights | drill | code | `early_stop(val_losses, patience)` → (stop epoch, best epoch); ties keep the earlier; patience 0 | edge case to add: add a case where the best epoch is the last one | accept patience counted from best or from last improvement if stated |
| 35 | BatchNorm1d forward and backward | challenge | code | running mean/var with momentum; eval uses running stats; backward by finite differences (rel. error < 1e-5); batch of 1 in train mode raises `ValueError` | edge case to add: add a batch of size 1 and a check of running-stat update; only 3 hints for a challenge: add a staged ladder | accept caching variables in any form; a finite-difference check as a bonus; offer an optional harder variant |
| 36 | When batch norm misleads you | deep | explain | train/eval mismatch, tiny batches, why layer norm exists; checklist of 4 points | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## H. Debugging (Ch. 12)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 37 | Diagnose a network that will not learn | challenge | code | `diagnose(net, X, y)` → dict of checks (initial loss ≈ ln C, can overfit 20 examples, every grad non-zero, update/weight ratio ≈ 1e-3); four broken nets in the test (lr = 10, shuffled labels, all-zero init, no non-linearity) each raise the right flag | edge case to add: add a fourth broken variant (wrong sign of the update); only 3 hints for a challenge: add a staged ladder | accept any diagnosis string or flag that matches the cause; add more than one fix path; offer an optional harder variant |
| 38 | Hidden units that are copies | applied | code | `hidden_copies(net)` counts identical hidden columns; constant init gives all copies after training, He init gives 0 | edge case to add: add a case with three identical units | accept symmetry measured by weights or by activations |

## I. Project: a NumPy neural-network library (Ch. 13)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 39 | Save and load the library's state | applied | code | `save_state(net, path)` / `load_state(net, path)` with `np.savez` into `tmp_path`; predictions identical; a wrong shape raises `ValueError` naming the layer | edge case to add: add a round trip with a changed layer size that must fail loudly | accept npz, json or pickle-free dict formats |
| 40 | Build: a NumPy NN library | challenge | code | `assessment = "build"`; `Linear, ReLU, Tanh, Dropout, BatchNorm1d, Sequential`, `SGD`, `Adam`, `train`; tests like Ch. 13.3: gradient check per layer, overfit one batch, initial loss ≈ ln 10, digits accuracy ≥ 0.90 on 2 seeds (`load_digits`, NumPy only, ≤ 15 s) | uses sklearn load_digits (ok, no torch); 3 short asserts: say which layer failed, and ship digits as a fixture as in ml.02+; only 3 hints for a challenge: add a staged ladder | offer an optional optimiser swap (SGD momentum vs Adam) and a second dataset; add a second input shape and accept any valid loop or vectorised solution; offer an optional harder variant |

## Module summary

- Explain problems p002, p017, p022, p036 have only 2 hints and no tick-box rubric with a pass line; add a third hint and score the checklist.
- Bare assert in p023 (line 28, f.data == 16.0): add a message. p026 has only 3 test functions; p029 and p040 need sklearn (fine without torch, but a shipped digits/moons fixture is safer).
- Trace problems p003, p007, p011, p014, p018, p025, p028, p031: expected.txt reproduced by running the snippet (all matched); no defects found there.
- Flexibility (not verified by reading): p015, p020, p027, p035 are the best candidates to check for tolerance and optional harder variants.
- Review depth: AST scan of all tests plus a skim of hints, solutions and a handful of tests; most per-row notes are scan-driven, not a full read.

## Counts check

Tiers: drill 1, 2, 3, 4, 5, 6, 9, 11, 13, 16, 19, 23, 30, 34 = 14; applied 7, 8, 10, 12, 14, 18, 21, 24, 25, 29, 31, 33, 38, 39 = 14;
deep 15, 17, 20, 22, 26, 27, 28, 32, 36 = 9; challenge 35, 37, 40 = 3. Total 40.
Trace (8): 3, 7, 11, 14, 18, 25, 28, 31. Explain (4): 2, 17, 22, 36. Code: 28. One of each assessment: 22, 18, 21, 40.

## Risks and open questions

- p29/p40 use sklearn datasets: fine here (no torch), but check the whole test file stays under 20 s on the reference.
- ReLU kinks make finite differences flaky: build test inputs with `|z| > 1e-3` for every pre-activation (assert it in the test helper).
- p37 depends on exact thresholds for "≈": state them in `problem.md` (e.g. |initial loss − ln C| < 0.3).
