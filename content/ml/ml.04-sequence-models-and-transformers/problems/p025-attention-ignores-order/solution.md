## Walk-through

**No mask, no positions.** Token `j`'s output is `softmax(q_j · K / √d) V` where `K`, `V` hold all tokens. Shuffling permutes the rows
of `K` and `V` together, which changes neither the softmax-weighted sum nor `q_j`. So shuffled row `i` (token `perm[i]`) equals
`y[perm[i]]`: True at columns 2, 0, 3, 1, and `y_perm == y[perm]` is True. The layer cannot tell order.

**With positions.** Shuffled row `i` is `x[perm[i]] + pos[i]`, a different vector from `x[perm[i]] + pos[perm[i]]` (the position moved
with the slot, not with the token), so the outputs change: False. Order now matters.

**Causal.** Row `i` sees only the first `i + 1` rows of the *shuffled* sequence, which is a different set of tokens than before, so
the equality fails: False. But the **last** row sees all tokens, and its query is token `perm[3] = 1`: exactly the non-causal `y[1]`.
True.

## The lesson

Order enters a transformer only through **positional encodings** and **masks**. A causal mask alone already leaks a little order
(position `t` sees `t + 1` tokens), which is why some causal models work even without explicit positions, but every standard model adds
them.
