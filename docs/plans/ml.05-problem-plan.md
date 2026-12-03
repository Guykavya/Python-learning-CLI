# Problem plan: ml.05 Fine-tuning pretrained models (30 problems)

Rules: [README.md](README.md), table format of [dsa.07-problem-plan.md](dsa.07-problem-plan.md), **ml track notes M1–M5 in
[ml.01-problem-plan.md](ml.01-problem-plan.md)**. Function style. Ids `ml.05.p001`…`p030`.
**Mix:** 11 drill, 11 applied, 6 deep, 2 challenge. **Kinds:** 23 code, 4 trace, 3 explain.
**assessment:** explain = p022, trace = p016, fix = p013, build = p030.
**★ core set (12):** p1, p2, p3, p6, p8, p11, p13, p16, p17, p22, p24, p30.

## Testing notes

- **No Hub, ever.** The chapter downloads ~310 MB once; the problems do not. Models come from a small config built in the test or
  solution: `BertConfig(vocab_size=len(vocab), hidden_size=32, num_hidden_layers=2, num_attention_heads=2, intermediate_size=64,
  max_position_embeddings=16, num_labels=2)` → `BertForSequenceClassification(cfg)`. `conftest.py` sets `HF_HUB_OFFLINE=1` (M2) and
  monkeypatches `from_pretrained` to raise in p1, so a solution that tries to download fails with a clear message.
- Tokenisers: a `tokenizers` WordLevel model with a `Whitespace` pre-tokeniser wrapped in `PreTrainedTokenizerFast`. Measured: 2.0 s,
  72 MB; `padding=True` gives e.g. `{'input_ids': [[4, 6, 0, 0], [5, 5, 6, 1]], 'attention_mask': [[1, 1, 0, 0], [1, 1, 1, 1]]}` for
  vocab `[PAD]=0, [UNK]=1, [CLS]=2, [SEP]=3, good=4, bad=5, film=6` and texts "good film", "bad bad film here".
- Data: a synthetic sentiment set generated in the test (filler words + exactly one positive or negative word, seeded `random.Random`).
  Measured: the tiny BERT above, 150 AdamW steps (lr 3e-3, batch 32) on 200 examples → held-out accuracy 1.0 on seeds 0, 1, 2;
  ~1.3 s per seed after a ~5 s import; whole script 9.8 s, RSS 436 MB.
- **Memory is tight (M1):** torch + transformers + tiny BERT + optimiser reached **VmPeak 994 MB** (cap 1,024 MB). Rules:
  never import `datasets` in a torch test (measured: pyarrow "failed to map segment" → ImportError); no sklearn, scipy or pandas with torch;
  import `peft` only in p19 (the parent session measured tiny BERT + peft LoRA at 455 MB RSS, 8 s). `datasets` alone is fine
  (VmPeak 563 MB), so p4 is a torch-free problem.
- Evaluation problems (p23–p28) work on NumPy arrays of predictions given by the test: no model, no torch, so sklearn is allowed there.
- Reuse the chapter's names: `n_params`, `stratified_subset`, `count_overlap`, `encode`, `make_batch(ids, labels, idx, pad_id)`,
  `_is_head`, `build_model(cfg)`, `n_trainable`, `predict_proba`, `train`, `LoRALinear`, `add_lora`, `memory_gb`, `paired`, `ece_table`,
  `report`, `save_artifact`, `Classifier`.

## A. The Hugging Face stack, offline (Ch. 1)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | A tiny model from a config ✅ | drill | code | `tiny_classifier(vocab_size, num_labels, seed)`; < 100,000 parameters; logits `(N, num_labels)`; same seed same weights; `from_pretrained` is never called | edge case to add: add an invalid config key | accept dict or dataclass config; seeded checks pin one init, so assert properties over 3 seeds |
| 2 | A local tokeniser ✅ | drill | code | `make_tokenizer(words)` → `PreTrainedTokenizerFast`; special tokens with fixed ids; unknown word → `[UNK]`; `padding=True`, `truncation`, `max_length` | 7 exact == checks on floats or lists; edge case to add: add an empty string and an unseen character | accept dict or list vocabulary; exact comparisons pin one float order; use approx |
| 3 | Padding and the attention mask ✅ | drill | trace | `⚠ HAND-TRACE` `input_ids` and `attention_mask` for three sentences with the vocabulary in `problem.md`; print the lists | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 4 | A `datasets.Dataset` from Python data ✅ | applied | code | `Dataset.from_dict`, `map(batched=True)`, `train_test_split(seed=...)`; no `load_dataset`; no torch in this problem (memory) | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add an empty dataset and an out-of-range index | accept a map-style Dataset subclass or any object with __len__ and __getitem__ |

## B. Data and honest baselines (Ch. 2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 5 | Majority and keyword baselines ✅ | drill | code | `majority_baseline(y_train, y_test)` and `keyword_baseline(texts, pos_words, neg_words)` accuracies on inline data | edge case to add: add a tie between classes | accept either tie-break if stated |
| 6 | Leaks between train and test ✅ | applied | code | `count_overlap(train_texts, other_texts)` after normalising (lower case, collapsed spaces); exact duplicates counted once | 2.0 s wall-clock assertion for the set-based check: use a size-scaling check instead; edge case to add: add near-duplicate text with different case or spacing | accept normalisation of your choice if it catches the listed cases |
| 7 | A stratified subset ✅ | drill | code | `stratified_subset(y, n, seed)`; class shares kept (±1 example); deterministic; n larger than the data raises | 2 assert message(s) under 30 chars do not name the mistake; edge case to add: add a class smaller than the subset share | accept any seed or split rule that keeps proportions |

## C. Frozen features (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 8 | Mean pooling with a mask ✅ | applied | code | `masked_mean(hidden, mask)`; adding padding does not change a sentence's vector; equals the unpadded mean | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add an all-masked row | accept manual sum over mask or masked_fill; seeded checks pin one init, so assert properties over 3 seeds |
| 9 | The base model is not a classifier yet ✅ | drill | explain | the head is new and random; what "newly initialized" warnings mean; why a linear probe comes first; checklist of 3 points | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## D. Fine-tuning and what goes wrong (Ch. 4–5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 10 | Batches with dynamic padding ✅ | drill | code | `make_batch(ids, labels, idx, pad_id)` pads to the longest sequence in the batch, not the global maximum; mask matches | one bare shape assert (4, 8): say which batching rule (pad to batch max, not global max) it checks; edge case to add: add an all-padding row | accept bool or float masks |
| 11 | A fine-tuning loop ✅ | applied | code | `fit_classifier(model, data, epochs, lr, seed)` with AdamW, linear warm-up and clipping; overfits 16 examples to accuracy 1.0; held-out accuracy ≥ 0.9 on the synthetic set (measured 1.0 on 3 seeds) | edge case to add: add a check on eval-mode switching | accept any optimiser and lr that passes the loss drop; seeded checks pin one init, so assert properties over 3 seeds |
| 12 | Warm-up then decay ✅ | drill | trace | `⚠ HAND-TRACE` learning rate at steps 0–9 for linear warm-up over 2 steps, linear decay to 0 at step 10, peak 1e-3 (`:.6f`); the formula is given in `problem.md` (do not rely on a library function's off-by-one) | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 13 | Fix: training on sorted data ✅ | applied | code | `assessment = "fix"`; the given loop iterates label-sorted data without shuffling, so batches hold one class and accuracy swings; fix with a seeded shuffle; the test checks mixed labels in the first batches and held-out accuracy ≥ 0.9 | edge case to add: add a check on label order per batch | accept shuffle at dataset or loader level; seeded checks pin one init, so assert properties over 3 seeds |
| 14 | A learning rate that destroys the model ✅ | deep | explain | why too large a rate wipes out what pretraining learned and why too small does nothing; warm-up; checklist of 4 points | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |
| 15 | Freeze all but the head ✅ | applied | code | `freeze_body(model)` using `_is_head(name)`; trainable count equals the classifier's parameters; the optimiser gets only trainable ones | 2 assert message(s) under 30 chars do not name the mistake; edge case to add: add a check that BatchNorm stats stay frozen in eval | accept requires_grad toggling or optimiser param groups; seeded checks pin one init, so assert properties over 3 seeds |
| 16 | Trainable parameters by hand ✅ | deep | trace | `assessment = "trace"`; `⚠ HAND-TRACE` for the tiny config: total parameters, head only, and LoRA r = 4 on query and value in 2 layers (2 · L · r · (d_in + d_out)); print each count | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |

## E. LoRA and parameter-efficient fine-tuning (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 17 | `LoRALinear` from scratch ✅ | applied | code | B starts at zero so the output equals the base layer; only A and B train; scale = alpha / r; `merged()` gives the same outputs (allclose 1e-6) | 2 assert message(s) under 30 chars do not name the mistake; edge case to add: add a rank-1 and a zero-init check (output equals base at start) | accept any init that keeps the start identity; seeded checks pin one init, so assert properties over 3 seeds |
| 18 | Add LoRA to BERT ✅ | deep | code | `add_lora(model, targets, r, alpha)` replaces `query`/`value` Linear modules in place by name; forward unchanged at init; trainable fraction < 10% | edge case to add: add a rank-1 and a zero-init check (output equals base at start) | accept any init that keeps the start identity; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |
| 19 | Our LoRA against `peft` ✅ | challenge | code | same trainable count as `get_peft_model(LoraConfig(r, target_modules=["query", "value"], task_type="SEQ_CLS"))` minus the head; after copying A and B, the same logits (atol 1e-5); the only problem that imports peft | only 3 test functions; edge case to add: add a rank-1 and a zero-init check (output equals base at start); only 3 hints for a challenge: add a staged ladder | accept any init that keeps the start identity; seeded checks pin one init, so assert properties over 3 seeds; offer an optional harder variant |
| 20 | Adapters are small files ✅ | applied | code | `save_adapter(model, path)` stores only LoRA and head weights; the file is < 10% of the full state dict; loading into a fresh base reproduces the logits | edge case to add: add a size comparison against the full state dict | accept save of adapter keys only by filter; seeded checks pin one init, so assert properties over 3 seeds |
| 21 | Memory arithmetic ✅ | drill | trace | `⚠ HAND-TRACE` `memory_gb(n_total, n_trainable)` (4 bytes per weight + 12 per trainable weight) for 67M parameters, full fine-tuning against LoRA with 0.6M trainable (`:.2f`) | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 22 | Why LoRA works ✅ | deep | explain | `assessment = "explain"`; a low-rank update, the frozen base, the zero-initialised B, the choice of rank and targets; checklist of 4 points | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## F. Evaluating a fine-tuned model (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 23 | Metrics from predictions ✅ | drill | code | accuracy and macro-F1 by hand (NumPy) equal sklearn's; a class with no predictions gives F1 0 without a warning | two bare accuracy asserts; the test compares against sklearn, so require it or hand-code the expected values; edge case to add: add a class never predicted | accept dict or tuple return |
| 24 | Is A really better than B? ✅ | applied | code | `paired(pa, pb, y, n_boot, seed)` → difference and 95% interval; identical models → interval [0, 0]; a clearly better model → lower bound > 0 | bare assert that diff == 0.0 and only_A == only_B == 0: split and explain which identical-model case fails; edge case to add: add identical models (diff must be 0) | accept paired bootstrap or sign test if the statement names the output |
| 25 | Discordant pairs by hand ✅ | deep | code | `discordant(correct_a, correct_b)` → (A right B wrong, A wrong B right) and the accuracy difference; equals a loop; explains in `problem.md` why only discordant pairs matter | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add all-tied predictions | accept O(n^2) or smarter counting; offer an optional harder variant |
| 26 | Expected calibration error ✅ | applied | code | `ece_table(conf, correct, bins)`; a hand-checked 10-example case; the bin edge rule (right-inclusive) stated and tested | edge case to add: add empty bins and a single sample | accept equal-width bins only as stated; equal-mass as a bonus |
| 27 | Behavioural tests ✅ | deep | code | `invariance_failures(predict, pairs)` and `directional_failures(predict, pairs, expected)`; the test passes fake `predict` functions with known failures | edge case to add: add a tolerance case near the threshold | accept any perturbation set that triggers the tested behaviours; offer an optional harder variant |
| 28 | Look at the most confident errors ✅ | drill | code | `top_errors(texts, probs, y, k)` sorted by confidence, ties by index; returns text, label, prediction, confidence | 2 assert message(s) under 30 chars do not name the mistake; only 3 test functions; edge case to add: add fewer errors than k | accept argsort or heapq |

## G. Project: a fine-tuned classifier (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 29 | Package it and predict ✅ | applied | code | `save_artifact(dir, model, tokenizer, cfg, metrics)` and `Classifier.load(dir).predict(texts)` → labels and probabilities; padding a batch does not change any logit (Ch. 9.7) | one bare assert on label and confidence after reload: add a message about missing id2label in the saved config; edge case to add: add a fresh-process load | accept json plus weights files in any layout; seeded checks pin one init, so assert properties over 3 seeds |
| 30 | Build: fine-tune and prove it beats the base ✅ | challenge | code | `assessment = "build"`; on the synthetic set: majority baseline, frozen-body linear probe, full fine-tuning; a report dict with each held-out accuracy and the paired interval of fine-tuned vs probe; tests: report keys, fine-tuned ≥ majority + 0.3, interval computed on the held-out split only; ≤ 20 s | only 3 hints for a challenge: add a staged ladder | add a second input shape and accept any valid loop or vectorised solution; offer an optional harder variant |

## Counts check

Tiers: drill 1, 2, 3, 5, 7, 9, 10, 12, 21, 23, 28 = 11; applied 4, 6, 8, 11, 13, 15, 17, 20, 24, 26, 29 = 11; deep 14, 16, 18, 22, 25, 27 = 6;
challenge 19, 30 = 2. Total 30.
Trace (4): 3, 12, 16, 21. Explain (3): 9, 14, 22. Code: 23. One of each assessment: 22, 16, 13, 30.
For a fifth trace, turn p25 into one (print the discordant counts and the accuracy difference for 8 given examples).

## Risks and open questions

- **Biggest risk in the ml track:** 994 MB VmPeak leaves ~50 MB. A newer transformers or torch could push it over the cap and every
  model test would fail with a confusing MemoryError. Suggested engine change (ask Kavya): a per-problem memory setting in
  `problem.toml` (e.g. `memory_mb = 2048`) read by `runner.py`; ml.05 would use it. Plans do not depend on it.
- p19 (peft) VmPeak not measured with the optimiser: measure before writing; drop to "same trainable count only" if it exceeds the cap.
- p30 thresholds: synthetic data is easy (1.0 measured); make it harder (two sentiment words, one negated) if the comparison should be interesting.

## Measured while writing (2026-11-30, `ulimit -v 1048576`, runner env, reference solutions)

| problem | VmPeak | test file wall time |
|---|---|---|
| p030 build (tiny BERT, probe + full fine-tuning + bootstrap) | 956 MB | 15.5 s |
| p011 fine-tuning loop | 955 MB | 15.5 s |
| p013 fix (sorted data) | 955 MB | 15.8 s |
| p019 peft (no optimiser in the test) | 952 MB | 13.5 s |
| p018 add LoRA | 941 MB | 13.4 s |
| p029 artefact (save/from_pretrained) | 939 MB | 13.0 s |
| p015 / p001 / p008 / p020 | 939 / 935 / 935 / 935 MB | 12-13 s |
| p004 `datasets` alone | 542 MB | 3.6 s |

## Module summary

- Bare asserts in p010, p023 (two), p024, p029: add messages first; p023 also depends on sklearn.
- p006 has a 2.0 s wall-clock assertion; p019 and p028 have only 2 to 3 test functions.
- p003 and p016 traces import transformers and were not verified; p012 and p021 were verified.
- Hints lengths are short in p005, p006, p025 (under 450 chars): add a pseudocode hint.
- Review depth: AST scan plus skim; no HF model was loaded.

- **Two hidden threads nearly hit the cap** (each adds ~70 MB of address space): `save_pretrained` shows a tqdm progress bar whose
  monitor thread pushed VmPeak to 1,018 MB, and `from_pretrained` (transformers 5.x) loads with a `ThreadPoolExecutor` (1,019 MB).
  Every ml.05 `conftest.py` now sets `HF_HUB_DISABLE_PROGRESS_BARS=1` and `HF_DEACTIVATE_ASYNC_LOAD=1` (with them: 883 MB).
  Reuse this in ml.06/ml.07 whenever a test saves or loads a model.
- p019: tiny BERT + peft + AdamW measured 900 MB without pytest, so the full plan was kept (no fallback). `merge_and_unload()` added
  72 MB (1,001 MB in pytest), so the test does not call it.
- Without `OPENBLAS_NUM_THREADS=1` the p030 reference script reached 1,006 MB: the conftest line matters.
- Synthetic set: held-out accuracy 1.0 on seeds 0, 1, 2 for p011 and p013 (shuffled and sorted input); threshold 0.9.
  p030 (seed 0/1/2): majority 0.535/0.465/0.510, base 0.535/0.535/0.510, probe 0.995/0.980/1.000, fine-tuned 1.000 all;
  threshold fine-tuned ≥ majority + 0.3. The plan's harder "negation" variant was tried (one sentiment word, "not" flips it): fine-tuned
  accuracy 0.49-1.0 across seeds and settings within a test's time budget, so it was not used; p030 reports honestly that the probe
  is about as good on this easy task.
- Deviations: p002 uses the chapter's `BertTokenizer(vocab=..., do_lower_case=True)` (a `TokenizersBackend` in transformers 5)
  instead of a `tokenizers` WordLevel model, which the chapter never shows. p017 keeps the chapter's `merged()` (plan: `merge()`).
  p026 uses the chapter's edge rule (`[lo, hi)`, last bin closed at 1.0). p029 keeps the chapter's `Classifier(directory)`
  constructor (plan: `Classifier.load`).
