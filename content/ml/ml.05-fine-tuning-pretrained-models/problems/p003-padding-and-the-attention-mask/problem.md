# Padding and the attention mask

Chapter section 1.2. A BERT tokeniser adds `[CLS]` at the start and `[SEP]` at the end, maps unknown words to `[UNK]`, lower-cases the
text (an *uncased* model), and with `padding=True` pads every row with `[PAD]` to the length of the **longest row of this call**. The
attention mask is 1 on real tokens (special tokens included) and 0 on padding. With `truncation=True, max_length=n`, a row longer than
`n` is cut, keeping `[CLS]` first and `[SEP]` last.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
from transformers import BertTokenizer

vocab = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", "the", "film", "was", "good", "not", "bad"]
tok = BertTokenizer(vocab={w: i for i, w in enumerate(vocab)}, do_lower_case=True)

texts = ["The film was good", "not bad", "the film was not that bad"]
enc = tok(texts, padding=True)
for ids, mask in zip(enc["input_ids"], enc["attention_mask"]):
    print(ids, mask)

short = tok(texts, padding=True, truncation=True, max_length=5)
for ids in short["input_ids"]:
    print(ids)
print(sum(map(sum, enc["attention_mask"])))
```

## Example

`tok(["not good"], padding=True)["input_ids"]` is `[[2, 9, 8, 3]]`: a single row needs no padding.

## After you answer

What would the model see for row 2 if you passed `input_ids` but forgot the `attention_mask`?
