## Model answer

A wrong answer has **two possible causes**: the right passage was never retrieved (retrieval failed), or it was retrieved and the answer step still got it wrong (generation failed). The end-to-end score cannot tell them apart, so you can spend a week improving the wrong stage: a bigger answer model cannot answer from a passage that was never given to it, and a better retriever does not help when the right passage is already in the prompt.

Retrieval is also **cheap to measure**: `retrieval_hit` and recall@k need only the ids of the retrieved chunks and the gold document, no model and no judge, so it can be run on every change.

The table localises the problem. In the **hit** row 31 answers are correct and 18 are not: the system found the passage and still failed 18 times, which points at the **answer step** (here a crude sentence picker with a coverage threshold: paraphrased questions score 0 even when retrieved). The **miss** row has only 7 cases and none of them is correct, because **generation can only use what was retrieved**: those 7 are retrieval problems (the chapter's paraphrased questions). So the order of work is: first the 18 "hit but wrong" cases (answer extraction, refusal threshold), then retrieval for paraphrases (hybrid search, better embeddings). Each failure should be read by a human; the table says where to look, not why.

**Checklist: your answer should mention**
- [ ] **two stages** (retrieval and generation) with separate failure modes
- [ ] ★ **diagnose which failed** before changing something; the wrong fix wastes work
- [ ] **retrieval metrics need only ids** (cheap, no judge)
- [ ] **generation can only use what was retrieved**: the miss row cannot be correct
- [ ] ★ a concrete reading of the table (18 hit-but-wrong, 7 misses) and what to do first

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
