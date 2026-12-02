## Hint 1

At the step that predicts token number `j` of the output list, which ids may the model see if it can hold at most 8? What does
`ids[-8:]` return when `ids` has only 3 elements?

## Hint 2

Only the last position's logits predict the next token: `model(context)[:, -1]` is `(1, V)`. Keep `ids` as a Python list and build
the context tensor fresh at every step.

## Hint 3

```text
if not prompt_ids: raise ValueError
model.eval(); g = Generator().manual_seed(seed); ids = list(prompt_ids)
repeat n_new: logits = model(tensor([ids[-block_size:]]))[:, -1]
              nxt = argmax(logits) if greedy else multinomial(next_token_probs(logits, ...), 1, generator=g)
              ids.append(int(nxt))
return ids
```
