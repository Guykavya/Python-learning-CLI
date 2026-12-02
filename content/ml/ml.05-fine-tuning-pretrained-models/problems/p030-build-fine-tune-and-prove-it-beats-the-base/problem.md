# Build: fine-tune and prove it beats the base

Chapter sections 3, 4, 7 and 9: the module's project in miniature, offline. The syllabus outcome is a **claim**: "the fine-tuned
model beats the base model on a held-out set". Here you produce the evidence for it, with the comparisons the chapter's checklist
(7.6) asks for, on one held-out split.

Offline there is no downloaded model, so the "pretrained" model is a tiny BERT built from a config (p001). Write
`run_experiment(train_ids, train_y, test_ids, test_y, vocab_size, pad_id, seed=0, epochs=22, lr=3e-3)`. The ids are lists of token
ids (`[CLS] ... [SEP]`, different lengths, no padding), the labels 0/1. Do, in this order:

1. **majority**: the accuracy on the test labels of always predicting the most common **training** label (ties: the smaller);
2. build the model: `torch.manual_seed(seed)`, then `BertForSequenceClassification(BertConfig(vocab_size=vocab_size, hidden_size=32,
   num_hidden_layers=2, num_attention_heads=2, intermediate_size=64, max_position_embeddings=16, num_labels=2))`;
3. **base**: its test accuracy as it is, untrained head, `eval()` mode (the starting point; chapter 3.1);
4. **probe**: with the body still untouched, mean-pool `model.bert(...).last_hidden_state` over real tokens (p008), standardise the
   features with the training mean and standard deviation, and train a linear classifier (`nn.Linear(32, 2)`, `torch.manual_seed(0)`,
   Adam `lr=0.05`, 300 full-batch steps, cross-entropy + `1e-3` × the squared weights) on the training features; its test accuracy;
5. **finetuned**: fine-tune the whole model with your `fit_classifier` of p011 (AdamW, warm-up 0.1, clipping 1.0, batches of 32,
   seeded shuffle, `epochs` and `lr` as given); its test accuracy;
6. the **paired** bootstrap of p024 (`n_boot=2000`, `seed=seed`) of fine-tuned against probe and against base, on the test split.

Return a dictionary with the keys `"n_test"` (`int`), `"majority"`, `"base"`, `"probe"`, `"finetuned"` (Python floats),
`"diff_vs_probe"`, `"ci_vs_probe"`, `"diff_vs_base"`, `"ci_vs_base"` (each `diff` = fine-tuned accuracy minus the other, each `ci` a
`(low, high)` tuple).

The tests generate the synthetic sentiment set (3–6 filler words plus one sentiment word; 200 training and 200 test reviews) and
check: the keys and types; each accuracy is a count over the `n_test` held-out reviews; the majority baseline uses the training
labels; **fine-tuned ≥ majority + 0.3** (measured: fine-tuned 1.000 on seeds 0, 1, 2, majority 0.535 / 0.465 / 0.510); the interval
against the base model excludes 0; each `diff` equals the difference of the two accuracies and lies inside its interval. The whole
test file must run in about 20 seconds: keep the model tiny. Use only torch, NumPy and transformers (no scikit-learn, SciPy, pandas or
`datasets`: with torch loaded they do not fit in the runner's 1 GiB memory limit).

## Example

The reference on seed 0 (reported numbers, your run should be close):

```text
n_test 200 | majority 0.535 | base 0.535 | probe 0.995 | finetuned 1.000
fine-tuned vs base : +0.465, 95% interval [+0.395, +0.535]
fine-tuned vs probe: +0.005, 95% interval [+0.000, +0.015]
```

## After you build it

Write the one-sentence claim these numbers support. Does fine-tuning beat the **probe** here? (On seeds 0 and 2 the interval
against the probe touches 0; on seed 1 the probe reached 0.980 and the interval was [+0.005, +0.040].) What does that say about
this easy task, and what would you change to make the comparison informative?
