## Model answer

1. **Keyword.** An exact code (`E-4012`) is a rare token; embeddings blur it with other codes, BM25 matches it exactly and its rarity gives it a high IDF.
2. **Keyword**, helped by context: `Aurora 3` and `waterproof` are exact terms. But the passage itself does not mention the product: it only works if the chunk is indexed **with its title** ("Aurora 3 Tent. Specifications. …").
3. **Vector.** A paraphrase: "compensated / send back" versus "reimbursed / returns". No shared content words, so BM25 has nothing to match; embeddings place related words close together.
4. **Vector** (mostly): "throw in the dryer" versus "dry it on low heat". Stemming helps a little (`dryer` does not stem to `dry` with a light stemmer), meaning helps more.
5. **Vector or a fuzzy keyword search**: a typo produces a term that matches nothing in BM25; character-based or subword embeddings are more forgiving. (Spelling correction is another fix.)
6. **Keyword.** Numbers are exact tokens; many embedders handle them poorly.
7. **Keyword.** A rare, specific term phrase: high IDF, exact match.
8. **Either, weakly.** A vague question has no good answer passage; both retrievers return something loosely related. This is where a refusal or a clarifying question is better than a confident answer.

**Exact tokens → keyword; paraphrase and synonyms → vector; hybrid when unsure.** Because real users send all of these, the robust default is **hybrid**: run both and fuse the rankings (reciprocal rank fusion), then rerank the shortlist.

**How to decide for my library:** build a test set of real questions with their answering passages (including paraphrases, codes and numbers), and **measure recall@k** for keyword, vector and hybrid; do not guess from intuition. Look at the misses: they tell you whether you need titles in the indexed text, better chunking, or a better embedder.

**Checklist: your answer should mention**
- [ ] ★ **exact tokens → keyword** (codes, numbers, rare terms, product names)
- [ ] ★ **paraphrase/synonym → vector** (different words, same meaning)
- [ ] typos and vague questions are hard for both (fuzzy matching, clarification, refusal)
- [ ] **hybrid when unsure** (fusion of both rankings)
- [ ] **measure recall, do not guess**: a test set with known answers

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
