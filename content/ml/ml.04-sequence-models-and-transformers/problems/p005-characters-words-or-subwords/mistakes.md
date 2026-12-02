- Saying a bigger vocabulary is "free" because lookups are fast. The embedding **and** the output layer grow with `V`, and the softmax
  runs over all `V` at every position.
- Claiming BPE "never has unknown tokens" without the condition: a character that was not in the base alphabet is still unknown. That is
  why byte-level BPE exists.
- Confusing **types** (distinct tokens, the vocabulary) with **tokens** (occurrences in the text, the sequence length).
- Choosing word tokenisation for code: identifiers are an open set, so the OOV rate is high.
- Forgetting that a context window is counted in **tokens**, not characters.
