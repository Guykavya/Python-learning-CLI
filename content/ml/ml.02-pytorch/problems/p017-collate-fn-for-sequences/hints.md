## Hint 1

`zip(*batch)` turns a list of pairs into a tuple of sequences and a tuple of labels. Which three things does a sequence model need
from a batch, and which of them does the chapter's version forget?

## Hint 2

`nn.utils.rnn.pad_sequence(list_of_seqs, batch_first=True)` pads with zeros at the end. The lengths are `[len(s) for s in seqs]`;
compute them **before** padding (afterwards every row has length `L_max`).

## Hint 3

```text
seqs, labels = zip(*batch)
padded  = pad_sequence(seqs, batch_first=True, padding_value=0)
lengths = long tensor of len(s) for s in seqs
return padded, lengths, long tensor of labels
```
