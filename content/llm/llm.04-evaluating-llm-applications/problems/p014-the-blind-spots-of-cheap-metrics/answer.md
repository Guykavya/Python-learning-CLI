## Model answer

**Exact match** rejects the correct paraphrase B because it is not word for word: it only accepts copies, so it punishes good answers (and would punish every fluent answer from a language model). **Token F1** gives the **wrong** answer C a score of 0.93 and the **correct** paraphrase B only 0.36: it measures word overlap, and **a number changed keeps the overlap**, while **length lowers F1 for correct answers** that are shorter or longer than the reference. It is a tripwire for large changes, not a correctness score. **Contains the gold phrase** separates B (right) from C (wrong) correctly, but it cannot see D's invented claim ("refunds are paid in cash" is false for this library): the right phrase is present, the rest is unchecked. **Support** (the share of the answer's words found in the sources, zero when a number is invented) catches D (0.50) and C (0.00), but it also gives the correct paraphrase B only 0.57, because `sent` and `back` are not in the source, so it cannot be a pass/fail on its own. A **negated** answer ("it does not weigh 2.9 kg") keeps every word of the gold phrase and scores well on overlap metrics too: negation keeps overlap.

**Combining.** Use the check that matches the failure you care about, and several: **contains the gold phrase** (or an exact check of the number) as the primary correctness test, **support** to catch unsupported additions, a **citation check** that the cited source really contains the answer, and a human or judge-model review of a sample for the rest. **Numbers need exact checks**, never overlap.

**Refusals.** E fails every metric, which is right for an answerable question and wrong for an unanswerable one, where refusing is the correct answer. A **refusal needs its own metric**, scored by whether the case is answerable: the false answer rate and the wrong refusal rate, reported together.

**Checklist: your answer should mention**
- [ ] exact match rejects correct paraphrases
- [ ] ★ **negation keeps overlap**; **a changed number keeps a high F1**
- [ ] **length lowers F1 for correct answers**
- [ ] **numbers need exact checks**; the gold phrase misses invented extra claims, support catches them
- [ ] ★ a combination of metrics, and **refusal needs its own metric** depending on answerability

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
