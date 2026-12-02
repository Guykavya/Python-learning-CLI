## Hint 1

Reuse your earlier pieces: `make_batch` (p010), `fit_classifier` (p011), `masked_mean` (p008), `paired` (p024). Which of them must
run **before** fine-tuning changes the weights?

## Hint 2

The base and probe numbers must come from the model *before* `fit_classifier` touches it: predict with the untrained model, extract
features with `torch.no_grad()`, train the probe, and only then fine-tune. Every accuracy is computed on the test split.

## Hint 3

```text
majority_label = most common train label (ties -> smallest); majority = mean(test_y == majority_label)
model = build(seed); p_base = predict(model, test)
xtr, xte = features(model, train), features(model, test); standardise with train stats; train Linear(32, 2) 300 Adam steps
fit_classifier(model, ...); p_ft = predict(model, test)
diff, ci = paired(p_ft, p_probe, test_y, seed=seed); same against p_base
```
