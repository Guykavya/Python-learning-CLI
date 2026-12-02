# Problem plan: ml.03 Computer vision (25 problems)

Rules: [README.md](README.md), table format of [dsa.07-problem-plan.md](dsa.07-problem-plan.md), **ml track notes M1–M5 in
[ml.01-problem-plan.md](ml.01-problem-plan.md)**. Function style. Ids `ml.03.p001`…`p025`.
**Mix:** 8 drill, 9 applied, 5 deep, 3 challenge. **Kinds:** 17 code, 5 trace, 3 explain.
**assessment:** explain = p010, trace = p007, fix = p015, build = p025.
**★ core set (10):** p4, p5, p7, p9, p10, p11, p14, p15, p22, p25.

## Testing notes

- torch only, plus Pillow for PNG files (p2, p25). No torchvision (not installed), no sklearn (M1). Digits from `fixtures/digits.npz` (M3).
- "Pretrained" networks are pretrained **by the test** (as the chapter does in Ch. 8.2): a small CNN trained ~150 steps on digits 0–4 (~0.5 s),
  then adapted to 5–9. Never a downloaded model.
- Image folders for p2/p25 are written by the test into `tmp_path` with Pillow, then the path is passed to the solution (R1).
- Reuse the chapter's names: `out_size`, `conv2d_naive(x, weight, bias, padding, stride)`, `receptive_field_formula`, `shape_table`,
  `ResBlock`, `TinyResNet`, `random_shift`, `random_hflip`, `add_noise`, `cutout`, `compose`, `predict_proba(model, X, tta)`, `grad_cam`,
  `freeze_features`, `train_mode(model, bn_fixed)`, `ImageFolderDataset`, `split_indices`, `Predictor`.
- Grad-CAM (p20) is tested on a synthetic task whose answer is known (the class is decided by a bright 2×2 square in one quadrant).
  Not measured yet: check the reference reaches the 80% "peak in the right quadrant" rate on 3 seeds before shipping.

## A. Images as tensors (Ch. 1)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | NCHW and per-channel normalisation ✅ | drill | code | `to_nchw(batch_hwc_uint8)`; `channel_stats(train)` and `normalise(x, mean, std)`; statistics from the training split only (the test passes train and val separately) | edge case to add: add a grayscale and an RGBA image | accept channels-first conversion by permute or transpose; seeded checks pin one init, so assert properties over 3 seeds |
| 2 | Read real image files ✅ | applied | code | `load_image(path, size)` with Pillow → float tensor `(3, H, W)` in [0, 1]; grey (L) and RGBA files become 3 channels; resize to `size`; round trip with a PNG the test wrote | edge case to add: add a missing-file and a non-image file case | accept PIL or numpy-based loading as the statement allows |

## B. Convolution, pooling, normalisation (Ch. 2–3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 3 | The output-size formula ✅ | drill | trace | `⚠ HAND-TRACE` `out_size(n, k, p, s, d)` for five layer specs (including stride 2 and dilation 2); print the sizes | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 4 | Multi-channel convolution by hand ✅ | applied | code | `conv2d_naive(x, weight, bias, padding, stride)` equals `F.conv2d` on random float64 input (batch 2, 3→4 channels, stride 1 and 2) | only 3 test functions; edge case to add: add stride 2 and padding 1 together | accept loops, unfold or F.conv2d as the referee; seeded checks pin one init, so assert properties over 3 seeds |
| 5 | The receptive field ✅ | deep | code | `receptive_field_formula(layers)` equals the field measured by the test (gradient of one output pixel w.r.t. the input) for 3 stacks | only 3 test functions; edge case to add: add a dilation case | accept formula or brute-force gradient probe; offer an optional harder variant |
| 6 | Parameter counts by hand ✅ | drill | trace | `⚠ HAND-TRACE` parameters of a 3×3 conv, a 1×1 conv, a depthwise conv (`groups = C`) and a bias-free conv; print the counts | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 7 | A shape table ✅ | drill | trace | `assessment = "trace"`; `⚠ HAND-TRACE` the chapter's `shape_table` output for a given stack (conv, BatchNorm2d, ReLU, MaxPool, conv, AdaptiveAvgPool, Flatten, Linear) on a `(2, 1, 8, 8)` input | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 8 | What BatchNorm2d averages over ✅ | applied | trace | `⚠ HAND-TRACE` per-channel mean and variance over (N, H, W) of a `(2, 2, 2, 2)` tensor given in full (`:.2f`) | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |

## C. Architectures (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 9 | A residual block ✅ | applied | code | `ResBlock(c_in, c_out, stride)` with a 1×1 projection when shape changes; output shapes; with the conv weights zeroed the block is identity + ReLU | edge case to add: add a case where in and out channels differ | accept 1x1 projection or other shortcut; seeded checks pin one init, so assert properties over 3 seeds |
| 10 | Why residual connections help ✅ | deep | explain | `assessment = "explain"`; gradient flow through the skip path, plain vs residual at depth 30 (Ch. 4.4); checklist: "identity path", "gradient", "depth", "degradation" | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |
| 11 | TinyResNet within a budget ✅ | challenge | code | ≤ 20,000 parameters; output `(N, 10)`; trained by the test for ≤ 300 steps: digits accuracy ≥ 0.85 on 3 seeds (measure the reference first) | 40 s wall-clock cap for training: fragile on slow CPUs; count steps or raise the cap; edge case to add: add a parameter-budget boundary case; only 3 hints for a challenge: add a staged ladder | accept any layout under the budget; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |

## D. Training a CNN (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 12 | Overfit one batch first ✅ | drill | code | `overfit_check(model, xb, yb, steps, lr)` → final loss; a healthy CNN goes below 0.05, one with a frozen first layer and a 1-unit bottleneck does not | edge case to add: add a second seed | accept any model size that memorises the batch; seeded checks pin one init, so assert properties over 3 seeds |
| 13 | Read the curves ✅ | applied | code | `curve_verdict(train_loss, val_loss)` → "underfit" / "overfit" / "good" / "diverged"; 8 hand-made curves with the rules stated in `problem.md` | edge case to add: add a flat-curve and a diverging-curve input | accept a returned label or a diagnosis dict |

## E. Data augmentation (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 14 | Augmentations as tensor functions ✅ | drill | code | `random_shift`, `random_hflip`, `add_noise`, `cutout`, `compose` with a `torch.Generator`; shape and dtype kept; same seed same output; a shift fills with zeros | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add a matmul with a 1-D operand | accept different internal layouts as long as .data and .grad behave; seeded checks pin one init, so assert properties over 3 seeds |
| 15 | Augment the training set only ✅ | applied | code | `assessment = "fix"`; the given dataset applies augmentation in every split, so validation scores change between calls; fix it; the test calls validation twice and requires identical results | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add a seeded-determinism and a batch-vs-single case | accept tensor ops by flip, roll or crop; seeded checks pin one init, so assert properties over 3 seeds |
| 16 | Not every augmentation keeps the label ✅ | deep | explain | why horizontal flips harm digit recognition but help photos of cats; how to choose augmentations; checklist of 3 points | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |
| 17 | Mixup ✅ | applied | code | `mixup(x, y, alpha, gen)` → mixed x, soft targets that sum to 1; λ in [0, 1]; the soft-target loss equals λ·CE(a) + (1−λ)·CE(b) | edge case to add: add lambda=0 and lambda=1 cases | accept sampling lambda inside or passed in; seeded checks pin one init, so assert properties over 3 seeds |
| 18 | Test-time augmentation ✅ | applied | code | `predict_proba(model, X, tta)` averages probabilities over the original and flipped images; rows sum to 1; for a flip-invariant model TTA changes nothing | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add a seeded-determinism and a batch-vs-single case | accept tensor ops by flip, roll or crop; seeded checks pin one init, so assert properties over 3 seeds |

## F. Looking inside a network (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 19 | Capture feature maps ✅ | drill | code | `feature_maps(model, x, layer_name)` with a forward hook; right shape; the hook is removed; an unknown name raises `KeyError` listing valid names | edge case to add: add a check that the hook is removed afterwards | accept hooks or manual forward through layers; seeded checks pin one init, so assert properties over 3 seeds |
| 20 | Grad-CAM ✅ | challenge | code | heat map has the feature map's spatial size, is ≥ 0, max 1; on the synthetic quadrant task the peak lies in the deciding quadrant for ≥ 80% of test images | edge case to add: add a negative-gradient case; only 3 hints for a challenge: add a staged ladder | accept hooks or autograd.grad; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |
| 21 | Grad-CAM by hand ✅ | deep | trace | `⚠ HAND-TRACE` two 2×2 feature maps and their gradients: channel weights (mean gradient), weighted sum, ReLU; print rows | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |

## G. Transfer learning (Ch. 8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 22 | Replace the head and freeze ✅ | drill | code | `adapt(model, n_classes, freeze)`: new head with the right `out_features`; feature parameters `requires_grad=False`; frozen BatchNorm stays in eval mode inside `train_mode(model, bn_fixed=True)` | edge case to add: add a check that BatchNorm stats stay frozen in eval | accept requires_grad toggling or optimiser param groups; seeded checks pin one init, so assert properties over 3 seeds |
| 23 | Different learning rates per part ✅ | applied | code | `param_groups(model, lr_body, lr_head)`; every trainable parameter in exactly one group; frozen ones in none | edge case to add: add a parameter that must appear in no group twice | accept param groups or two optimisers; seeded checks pin one init, so assert properties over 3 seeds |
| 24 | When transfer learning fails ✅ | deep | explain | source and target too different, tiny data, BatchNorm statistics; what to try; checklist of 4 points | only 2 hints and no partial-answer skeleton: add a third hint with a sentence stem per checklist point; also self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## H. Project: a fine-tuned classifier for a custom dataset (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 25 | Build: fine-tune on an image folder ✅ | challenge | code | `assessment = "build"`; `ImageFolderDataset(root)`, stratified `split_indices`, `fit` with a given "pretrained" checkpoint, `Predictor`; the test writes 20 PNGs per class for 5 classes into `tmp_path` and pretrains the source model itself; checks: split disjoint and stratified, only the head trains in frozen mode, accuracy ≥ a threshold set from 3 reference runs, artefact reloads with equal predictions; ≤ 20 s | 30 s wall-clock cap and 0.60/0.75 accuracy thresholds: confirm margin on slow CPUs and 3 seeds | add a second input shape and accept any valid loop or vectorised solution; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |

## Module summary

- Wall-clock caps in p011 (40 s) and p025 (30 s) with accuracy thresholds 0.85 and 0.60/0.75: confirm margins on slow CPUs.
- p004 and p005 have only 3 tests; explain problems p010, p016, p024 have only 2 hints and no rubric score line.
- Torch-based traces p006, p007, p008, p021 were not re-run by me; only p003 was verified by running.
- p025 (build) has 6 hints, the good model for other challenge problems.
- Review depth: AST scan plus skim of selected problems.

## Counts check

Tiers: drill 1, 3, 6, 7, 12, 14, 19, 22 = 8; applied 2, 4, 8, 9, 13, 15, 17, 18, 23 = 9; deep 5, 10, 16, 21, 24 = 5; challenge 11, 20, 25 = 3. Total 25.
Trace (5): 3, 6, 7, 8, 21. Explain (3): 10, 16, 24. Code: 17. One of each assessment: 10, 7, 15, 25.

## Risks and open questions

- p11, p20, p25 thresholds are not measured yet: run the reference on 3 seeds and set the threshold well below the worst run.
  **Measured 2026-11-30:** p11 TinyResNet (19,706 parameters), 150 Adam steps (not 300: 300 took ~11 s for 3 seeds): test accuracy
  0.975 / 0.972 / 0.975 on seeds 0/1/2, threshold 0.85. p20 Grad-CAM peak in the square's quadrant: 100% / 100% / 98.9%, threshold 80%
  (task: 2x2 square = class 1 against a 1x4 bar = class 0, same brightness, so the network must look at the shape). p25 head-only
  accuracy from a 0-4 source is noisy on 20 test images (0.60-0.95 over 6 seeds), so the accuracy check uses `finetune`:
  0.95 / 0.95 / 0.80 (worst of 6 seeds 0.75); threshold every seed >= 0.60 and mean >= 0.75. p25 whole test ~5 s, VmPeak 772 MB.
- p25 is the heaviest test (Pillow + torch + pretraining): keep images 8×8 or 16×16 and time it; split the build if it passes 20 s.
- Pillow + torch VmPeak not measured: check it stays under the cap (expect ~750 MB).
