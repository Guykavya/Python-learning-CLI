# A tiny model from a config

Chapter sections 1.1 and 9.7. `from_pretrained(name)` downloads a configuration and the trained weights. The **architecture** alone
comes from a configuration object, and building a model from it gives the same network with **random** weights: no internet, no
download, a few milliseconds. That is how the chapter's tests (9.7) and every problem of this module get a "pretrained" model offline.

Write `tiny_classifier(vocab_size, num_labels, seed)` that returns a `BertForSequenceClassification` built from

```python
BertConfig(vocab_size=vocab_size, hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
           intermediate_size=64, max_position_embeddings=16, num_labels=num_labels)
```

Rules the tests check:

- the model has **fewer than 100,000** parameters (the chapter's BERT-mini has 11 million);
- called on `input_ids` of shape `(N, T)` (with `T <= 16`) it returns `logits` of shape `(N, num_labels)`;
- the **same seed gives the same weights**, whatever the global random state was before the call; different seeds give a different
  head;
- the model is returned in **evaluation mode** (`model.eval()`), so two calls on the same input give the same logits (no dropout);
- `from_pretrained` is never called (the test makes it raise).

Use only `torch` and `transformers` (no scikit-learn, SciPy, pandas or `datasets`: with torch loaded they do not fit in the runner's
1 GiB memory limit).

## Example

```python
model = tiny_classifier(vocab_size=30, num_labels=2, seed=0)
sum(p.numel() for p in model.parameters())        # 19810
model(input_ids=torch.tensor([[2, 7, 9, 3]])).logits.shape   # torch.Size([1, 2])
```
