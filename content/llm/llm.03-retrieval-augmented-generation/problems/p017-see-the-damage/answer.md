## Model answer

**What the fixed cuts do.** An 80-character cut falls wherever the count ends: here in the middle of `defective` ("defectiv" / "e items"). The first chunk now says "Return shipping is free for defectiv", the second starts with "e items; for any other return…": the **answer is split across chunks**, and neither half matches a question about faulty items well (the word `defective` exists in neither as a whole word). In the table this shows as 3 answers cut in two and the lowest recall@1 (0.71).

**What overlap repairs.** With 25 characters of overlap the middle chunk contains "free for defective items" whole, so a fact shorter than the overlap survives in at least one chunk (0 answers cut, recall@3 up to 0.92). It does not stop cuts in the middle of words or sentences, it adds more chunks (more storage, more near-duplicate results), and a fact longer than the overlap can still be split.

**Why sentence and section chunks do better.** They never cut a sentence, so every fact is whole in some chunk; recall@1 rises to 0.92 to 0.96 with no answers cut, often with fewer chunks.

**Why the title matters.** "The fly has a waterproof rating of 5000 mm." **lacks the subject**: it never says "Summit 4". A question that names the product cannot match it by keyword, and the five other tents have the same sentence with other numbers. Indexing "Summit 4 Tent. Specifications. The fly has…" puts the product name into the indexed text: **the title adds context** (0.00 → 0.67 for product questions), while the reader still sees the original sentence.

**Choosing for a new library.** Start with structure-aware (section, then sentence) chunks with titles, pick a size that fits the prompt budget, then **measure with recall** on real questions and look at the misses before changing anything.

**Checklist: your answer should mention**
- [ ] ★ **answer split across chunks** (the `defectiv` / `e items` cut)
- [ ] overlap repairs short facts but not every cut, and adds chunks
- [ ] sentence or section chunks keep facts whole (numbers from the table)
- [ ] ★ the **chunk lacks the subject**; the **title adds context** (0.00 → 0.67)
- [ ] **measure with recall** on real questions before choosing

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
