# Package it and predict

Chapter sections 9.2, 9.6 and 9.7. A trained model is useful only as an **artefact**: a folder that someone else can load and call,
with the tokeniser that matches it, the configuration it was trained with, its measured metrics and the library versions.

Write:

1. `save_artifact(directory, model, tokenizer, cfg, metrics)`: create the folder (and parents), call `model.save_pretrained(dir)`
   and `tokenizer.save_pretrained(dir)`, and write `ftclf.json` (UTF-8) with `{"config": cfg, "metrics": metrics, "versions":
   {"python": ..., "torch": ..., "transformers": ...}}`. Here `cfg` is a dictionary with at least `"labels"` (the class names, in
   label order) and `"max_len"`.
2. `class Classifier` with `__init__(self, directory)`: read `ftclf.json`, load the tokeniser with `AutoTokenizer.from_pretrained(dir)`
   and the model with `AutoModelForSequenceClassification.from_pretrained(dir)` (a local folder: no internet), `eval()` mode.
3. `Classifier.predict(texts)`: accept one string or a non-empty list of strings; tokenise with `padding=True, truncation=True,
   max_length=max_len`, pass **both** `input_ids` and `attention_mask`, softmax the logits, and return one dictionary per text:
   `{"label": name, "confidence": float, "probs": [floats]}`. Raise `ValueError` for an empty list, a non-string item, an empty or
   blank text, or a text longer than `Classifier.MAX_CHARS = 5000` characters.

The tests build a tiny BERT and a word-level tokeniser (as in p001 and p002), save, load and compare. They check that the loaded
classifier gives the same probabilities as the in-memory model, that **padding a text inside a longer batch does not change its
probabilities** (chapter 9.7: the attention mask), that a text longer than the model's 16 positions is truncated instead of
crashing, and the input validation. Use only torch and transformers (no scikit-learn, SciPy, pandas or `datasets`).

## Example

```python
save_artifact(tmp / "art", model, tok, {"labels": ["negative", "positive"], "max_len": 16}, {"accuracy": 1.0})
clf = Classifier(tmp / "art")
clf.predict("a good film")
# [{'label': 'positive', 'confidence': 0.73..., 'probs': [0.26..., 0.73...]}]   (numbers depend on the model)
```
