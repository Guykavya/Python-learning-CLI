## Model answer

**What it fixes.** A general model does not know our documents: the 7-day refund, the $6.95 return label or the $12 zip repair are private, specific and may change next month. Asked directly, it will answer with plausible general knowledge, which for a support bot is a wrong answer with confidence. Retrieval looks up the few passages that answer the question and puts them in the prompt, so the model answers **from our text**, and the answer can carry **citations** (document and page) that a customer or an agent can check in seconds. Updating knowledge means re-ingesting a document, not retraining a model.

**Why not the alternatives.** Pasting the whole library into every prompt hits the **context window** as soon as the library grows (a real manual has hundreds of pages), costs tokens on every call, and buries the one relevant sentence among thousands. Fine-tuning teaches style and patterns, not reliable facts, gives no citations, and must be redone whenever a policy changes.

**What it does not fix.** Bad or outdated documents give bad answers with citations. If retrieval misses the right passage (**retrieval can fail silently**), the model answers from the wrong one or refuses. It does not add reasoning the model lacks, and retrieved text is untrusted input (a document can contain instructions).

**How to know it works.** Measure retrieval separately (recall@k on questions with known answers), check that answers cite sources and that their quotes really appear there, and keep a set of unanswerable questions to make sure the system says "not available" instead of guessing.

**Checklist: your answer should mention**
- [ ] ★ the **model does not know your documents** (private, specific, changing facts)
- [ ] **context window limits** and cost rule out pasting everything
- [ ] **citations make answers checkable**
- [ ] ★ **retrieval can fail silently**; bad documents give bad answers
- [ ] measure: recall@k, citation checks, unanswerable questions

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
