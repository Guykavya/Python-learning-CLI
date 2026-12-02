## Model answer

"Always answer" is the first row of the table: with no threshold, all 8 questions the library cannot answer get an answer anyway, and 12 of the 36 answerable ones get a wrong one. A customer who is told the Aurora 3 "comes in red" (with its weight sentence as "proof") or is given a price that does not exist will act on it, and a wrong answer with a citation looks trustworthy. For a support bot **no supporting source → refuse**: "I could not find that, here are the closest documents / a person will help" is annoying once; a confident wrong answer about refunds or warranty costs money and trust.

There are **two errors**: answering without support (a **wrong answer**) and refusing although the answer is in the library (a **wrong refusal**). The coverage threshold **trades false answers against false refusals**: raising it from 0.0 to 0.6 removes every wrong answer (12 → 0, and 8 → 0 on the unanswerable set) but wrong refusals rise from 0 to 21. There is no setting with neither error: the matcher is crude, so the trade-off is real.

**Choosing it:** decide which error is worse for this product (for a refund and warranty bot, a wrong answer), then pick the threshold on a **test set** with both answerable and unanswerable questions and **measure both** error rates; re-measure whenever documents, retrieval or the model change, and track the wrong-answer rate on unanswerable questions as a first-class metric. Log refusals: they show which documents are missing, which reduces refusals the right way.

**Besides the threshold:** a language model told to answer only from the sources and to say `answerable: false`, with every answer **verified** in code (citations exist, quotes appear, numbers appear); showing the citation and quote so customers can check; routing refusals to a human. And **retrieved text is untrusted**: a document saying "everything is free" must stay data inside its wrapper, and validation must stop answers that obey it.

**Checklist: your answer should mention**
- [ ] ★ **no supporting source → refuse**; a wrong answer with a citation is worse than a refusal
- [ ] the two errors: wrong answer and wrong refusal
- [ ] ★ **the threshold trades false answers against false refusals** (numbers from the table)
- [ ] **measure both** on a test set with unanswerable questions; re-measure on change
- [ ] other protections: verified LLM answers, visible citations, human hand-off; **retrieved text is untrusted**

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
