# See the damage

Chapter section 4.2. The chapter cut one section of the returns policy three ways:

```text
section text: Items marked Final Sale cannot be returned. Return shipping is free for defective items; for any other return the customer pays a $6.95 shipping label.

fixed 80 chars, overlap 0
   | Items marked Final Sale cannot be returned. Return shipping is free for defectiv
   | e items; for any other return the customer pays a $6.95 shipping label.
fixed 80 chars, overlap 25
   | Items marked Final Sale cannot be returned. Return shipping is free for defectiv
   | ping is free for defective items; for any other return the customer pays a $6.95
   | the customer pays a $6.95 shipping label.
sentences up to 100 chars
   | Items marked Final Sale cannot be returned.
   | Return shipping is free for defective items; for any other return the customer pays a $6.95 shipping label.
```

and measured BM25 retrieval on the Kestrel questions (24 answerable questions):

| chunking | chunks | recall@1 | recall@3 | MRR | answer cut in two |
|---|---|---|---|---|---|
| fixed 100, overlap 0 | 49 | 0.71 | 0.83 | 0.76 | 3 |
| fixed 100, overlap 30 | 55 | 0.75 | 0.92 | 0.84 | 0 |
| sentences ≤ 100 | 56 | 0.96 | 1.00 | 0.97 | 0 |
| by section (400) | 37 | 0.92 | 1.00 | 0.96 | 0 |

and, with sections of 400 characters, adding the title and heading to the indexed text: product-name questions recall@1 **0.00 → 0.67**.

Write in `answer.md` (about 200 to 300 words): why the fixed 80-character chunks hurt (use the example), what overlap repairs and what it does not, why sentence or section chunks do better, and why the title matters for the question "What is the waterproof rating of the Summit 4?" (its answer chunk is "The fly has a waterproof rating of 5000 mm."). End with how you would choose a chunking for a new library.
