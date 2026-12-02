## Hint 1

`collections.Counter(word_re.findall(text))` counts every token. Which tokens survive `min_freq`? How do you sort by "count high to
low, then alphabetically"? A `key` function can return a tuple.

## Hint 2

Sorting by `(-count, word)` puts the largest count first (because of the minus) and breaks ties alphabetically. The unknown-word rule
is the same `dict.get(token, 1)` trick as for characters.

## Hint 3

```text
counts = Counter(word_re.findall(text))
kept   = sorted(words with counts[w] >= min_freq, key=(-counts[w], w))
itos   = ["<pad>", "<unk>"] + kept
encode(s)   = [stoi.get(w, 1) for w in word_re.findall(s)]
unk_rate(s) = (number of ids equal to 1) / (number of ids), or 0.0 when there are none
```
