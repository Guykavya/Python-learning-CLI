- **Reading the permutation backwards** (row `i` equals `y[j]` where `perm[j] = i`): that gives `[False, True, False, False]` for row 0
  instead of column 2.
- **Thinking positions are shuffled with the tokens**: `pos` is added after shuffling, to the slots.
- **Expecting the causal shuffled output to equal some causal row**: each causal row sees a prefix of the shuffled sequence, a
  different set of tokens.
- **Forgetting that the last causal row sees everything**: it is ordinary full attention for that one query.
