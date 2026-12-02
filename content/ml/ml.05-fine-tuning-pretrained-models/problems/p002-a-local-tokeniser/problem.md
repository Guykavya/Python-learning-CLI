# A local tokeniser

Chapter sections 1.2 and 9.7. A pretrained model comes with its tokeniser; offline, the chapter's tests (9.7) build a **tiny** one
from a word list:

```python
vocab = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"] + WORDS
tok = BertTokenizer(vocab={w: i for i, w in enumerate(vocab)}, do_lower_case=True)
```

Write `make_tokenizer(words)` that returns such a tokeniser (`from transformers import BertTokenizer`), with these rules:

- the special tokens have fixed ids: `[PAD]` 0, `[UNK]` 1, `[CLS]` 2, `[SEP]` 3, `[MASK]` 4;
- the words follow from id 5 in the order given, **lower-cased**, each word **once** (a repeated word keeps its first id; no gaps);
- text is lower-cased, so `"Good"` and `"good"` get the same id; a word not in the list becomes `[UNK]` (id 1);
- `tok(text)["input_ids"]` is `[CLS]`, the word ids, `[SEP]`.

The tests also call it with `padding=True` (pad every row to the longest, mask 0 on padding) and with `truncation=True, max_length=...`
(the result keeps `[CLS]` first and `[SEP]` last).

## Example

```python
tok = make_tokenizer(["good", "bad", "film"])
tok("Good film")["input_ids"]                          # [2, 5, 7, 3]
tok("a good film")["input_ids"]                        # [2, 1, 5, 7, 3]   ("a" is unknown)
tok(["good", "bad bad film"], padding=True)["attention_mask"]   # [[1, 1, 1, 0, 0], [1, 1, 1, 1, 1]]
```
