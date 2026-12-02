## Hint 1

Write each sentence as tokens first: `[CLS] the film was good [SEP]`. Which word of the third sentence is not in the vocabulary? How
long is each row, and which is the longest?

## Hint 2

`padding=True` pads to the longest row **of this call**. After truncation to 5, what is the longest row?

## Hint 3

```text
lengths 6, 4, 8 -> pad to 8; masks are 1 for the real length then 0
truncate: keep [CLS] + the first 3 words + [SEP]; "not bad" (4 tokens) gets one [PAD]
last line: 6 + 4 + 8
```
