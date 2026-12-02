## Approach

Build the vocabulary list (special tokens first, then each lower-cased word once), turn it into a word-to-id dictionary, and let
`BertTokenizer` do the rest: lower-casing the text, splitting on spaces and punctuation, `[UNK]` for unknown words, `[CLS]`/`[SEP]`,
padding with the attention mask and truncation that keeps the special tokens.

## Code

```python
from transformers import BertTokenizer

SPECIAL = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"]


def make_tokenizer(words):
    vocab = list(SPECIAL)
    for w in words:
        w = w.lower()
        if w not in vocab:
            vocab.append(w)
    return BertTokenizer(vocab={w: i for i, w in enumerate(vocab)}, do_lower_case=True)
```

## Complexity

`O(V²)` for the membership test on a list; use a set alongside it for a large vocabulary (`O(V)`).

## Another way

`tok.save_pretrained(folder)` writes `tokenizer.json` and `tokenizer_config.json`; `AutoTokenizer.from_pretrained(folder)` reads them
back without internet. The `tokenizers` library can also build a word-level model directly (`models.WordLevel` with a `Whitespace`
pre-tokeniser) and wrap it in `PreTrainedTokenizerFast`; you then set the special tokens and the `[CLS] ... [SEP]` template yourself.
