## Model answer

**1. Length against vocabulary.** Words give the shortest sequences (11,899 tokens, 4.2 characters each) and characters the smallest
vocabulary (96). Each BPE merge adds one symbol to the vocabulary and, by gluing a frequent pair, removes tokens from the text: 100
merges cut the length to 29,119, 400 merges to 20,035. A token can only cover more text if there are more distinct tokens to choose from,
so a shorter encoding always needs a bigger vocabulary. Characters and words are the two ends of the same dial.

**2. What each costs.** The vocabulary sets the size of the **embedding table** (`V × C`) and of the **output layer** (`C × V`, one score
per token at every position, plus the softmax over `V`). With `V = 50,000` and `C = 768` each is 38 million parameters, often more than
the rest of a small model, and rare tokens' rows get few gradient updates. Long sequences cost compute and memory in every layer, and in
attention the score matrix grows with `T²`; a fixed context window of `T` tokens also holds **less text** when each token covers fewer
characters. A character model must also learn spelling before it can learn anything else.

**3. Unknown words.** The word tokeniser maps an unseen word to `<unk>`: the word is thrown away, and every unseen word becomes the same
symbol. It is worse than the 3.79% suggests because the unseen words are the informative ones (names, technical terms such as
`RuntimeError`), and a vocabulary trimmed to the frequent words makes it much worse (13.62% with 500 words). BPE always keeps the single
characters in its vocabulary, so any word made of known characters can be spelled from pieces (`" florbnaxify"` became `' f', 'l',
'or', ...`); the character tokeniser is the extreme case of the same guarantee.

**4. Bytes.** Characters are not a closed set: there are over 150,000 Unicode characters and new ones (emoji) appear. Any text in any
language is a sequence of UTF-8 bytes, and there are only 256 byte values, so a byte-level BPE starts from 256 symbols and never meets
an unknown one. Common multi-byte characters (`é` is 2 bytes) are merged back into single tokens by BPE.

**5. A code model.** BPE (byte-level). Words fail because identifiers are endless (`with_traceback`, `tracebackobj`) and code has
symbols and indentation that a word splitter handles badly; characters would make 2,048 tokens hold only about 2,000 characters of
code. Pick the number of merges by measurement: train BPE with a few vocabulary sizes, measure characters per token on held-out code and
the embedding/output cost (`2 × V × C` parameters), and stop where extra merges give little compression. Production code models use
vocabularies of roughly 30,000 to 100,000 tokens.

**Checklist: your answer should mention**
- [ ] ★ shorter sequences require a **larger vocabulary**; characters and words are the two extremes, BPE is the dial between them
- [ ] ★ a large `V` costs the **embedding table** and the **output layer** (`V × C` each)
- [ ] long sequences cost compute, **attention's `T²`**, and less text per context window
- [ ] unseen words become **`<unk>`** and are lost; rare words are the informative ones (3.79% / 13.62% measured)
- [ ] BPE and characters cannot produce `<unk>` because single characters are always in the vocabulary
- [ ] **bytes**: 256 base symbols cover every text, so nothing is ever unknown
- [ ] for code: **byte-level BPE**, merges chosen by **measuring** compression against parameter cost

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
