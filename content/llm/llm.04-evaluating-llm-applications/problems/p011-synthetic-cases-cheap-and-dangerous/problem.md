# Synthetic cases: cheap and dangerous

Chapter section 2.4. A teammate generates 500 evaluation questions from the documents with templates ("How much does the {product} weigh?", "What is the waterproof rating of the {product}?") and reports: "recall@1 is 0.97 on our new test set, much better than the 0.71 on the 44 hand-written questions".

What the chapter found about its own generated cases: they all use the document's **own words**, so keyword search finds them easily; they ask only what the templates know (numbers of products); they include look-alike duplicates of facts the hand-written set already covers (so one fact counts twice); and the generator also writes "What colour is the {product}?" questions that the library cannot answer, which test refusal rather than retrieval.

Write in `answer.md` (about 200 to 300 words): why the 0.97 cannot be compared with the 0.71, what the synthetic set **is** useful for, and how you would use it safely.
