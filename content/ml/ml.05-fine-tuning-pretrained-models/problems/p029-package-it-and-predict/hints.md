## Hint 1

`save_pretrained` writes `config.json` and `model.safetensors` (model) and `tokenizer.json` + `tokenizer_config.json` (tokeniser).
Which of the two `from_pretrained` calls needs which files? Where do the class names and `max_len` go?

## Hint 2

Validate before tokenising: `isinstance(t, str)`, `t.strip()`, `len(t)`. With `return_tensors="pt"` the tokeniser returns tensors;
pass `attention_mask` too, or padded texts change their answer.

## Hint 3

```text
enc = tokenizer(texts, padding=True, truncation=True, max_length=max_len, return_tensors="pt")
probs = softmax(model(input_ids=enc["input_ids"], attention_mask=enc["attention_mask"]).logits, dim=1)
return [{"label": labels[argmax], "confidence": float(max), "probs": p.tolist()} for p in probs]
```
