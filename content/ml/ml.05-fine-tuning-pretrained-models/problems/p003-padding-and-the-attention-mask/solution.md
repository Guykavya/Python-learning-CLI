## Walk-through

| text | tokens | ids | length |
|---|---|---|---|
| The film was good | `[CLS] the film was good [SEP]` | 2 5 6 7 8 3 | 6 |
| not bad | `[CLS] not bad [SEP]` | 2 9 10 3 | 4 |
| the film was not that bad | `[CLS] the film was not [UNK] bad [SEP]` | 2 5 6 7 9 1 10 3 | 8 |

`padding=True` pads to 8 with `[PAD]` = 0, and the mask is 1 for the real tokens. Truncated to 5, the long rows keep `[CLS]`, the
first three words and `[SEP]`; the short row (4 tokens) is then padded to the new longest length, 5. The mask sum counts real tokens:
6 + 4 + 8 = 18.

## The lesson

Padding is not data. Its ids are arbitrary (0 here) and the mask is what tells the model to ignore them. The length of a padded
batch depends on the **batch**, not on the sentence: this is the dynamic padding of chapter 3.1.
