# Keyword or vector: which for which question?

Chapters 3, 5 and 6. Keyword search (BM25) matches the **terms** of the question; vector search (embeddings) matches **meaning**, so a question can find a passage that uses different words. For each question below, say which retriever is more likely to find the answer (keyword, vector, or either) and why, in one line each:

1. "What does error code E-4012 mean?"
2. "Is the Aurora 3 waterproof?" (the passage: "The fly has a waterproof rating of 3000 mm.", in the document "Aurora 3 Tent")
3. "How do I get compensated when I send gear back?" (the passage: "Approved returns are reimbursed to the original payment method…")
4. "Can I throw my down bag in the dryer?" (the passage: "…dry it on low heat with clean tennis balls.")
5. "Warrenty on tents" (a typo)
6. "Orders over 75 dollars" (a number)
7. "What is the snow load rating?" (the rare term "snow load")
8. "Tell me about camping" (a vague topic)

The chapter's measurements on its Kestrel library: on the 24 ordinary questions BM25 and the LSA vectors both did well; on 12 **paraphrased** questions (sharing almost no words with their answer) BM25's recall dropped sharply while the vectors held up better; hybrid fusion (both rankings combined) was at least as good as the better single method on both sets.

Then write two or three sentences on how you would **decide** for your own library. Put everything in `answer.md` (about 250 to 350 words).
