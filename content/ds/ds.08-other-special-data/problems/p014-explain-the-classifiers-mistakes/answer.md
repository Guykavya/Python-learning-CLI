## Model answer

**Reviews: negation.** *Finding:* the unigram model errs on 61.6% of the reviews that contain "not" and on 9.3% of the others. *Evidence:* the slice table, and the exact explanation of "the item was not bad": the word `bad` contributes +0.778 towards the *negative* class while `not` has almost no weight (0.087), so the model has no way to represent "not bad". *Cause:* a bag of single
words throws word order away, so "not good" and "good" differ only by a word that carries little weight. *Action:* add bigrams, so `not bad` becomes a feature of its own. *Expected effect, measured:* the negation-slice error falls from 0.616 to 0.036 and accuracy from 0.714 to 0.928; the explanation of the same review now shows `not bad` +2.609.
The fix is a hypothesis **confirmed by re-measuring**, not assumed.

**Tickets: three hypotheses.** *Short tickets are harder* (12.6% errors against 5.1% for long ones): supported, because too few words are left to decide; ask for more detail or route short tickets to a person. *The model's confidence is an excellent signal*: close calls (gap below 0.1) are wrong 63.9% of the time and decisive predictions 3.1%, so **route the low-confidence predictions to a human**: about 83 of 600 tickets for most of the errors.
*Misspelt words hurt* is **not supported**: the error rate is not clearly higher with unknown words (0.067 and 0.100 against 0.082) and the worst slice has only 10 rows; a ticket usually keeps several correct keywords, so **no action** (do not build spelling correction now). A null result is a result. Looking at the errors themselves shows tickets with **two topics** (a billing word in a login ticket), which is ambiguity, not a modelling bug.

**What remains.** After the bigram fix 7.2% of the reviews are still wrong, 53 of 65 without negation: reviews that really mix both sentiments (the data contain a deliberately misleading word of the other sentiment), where counting n-grams cannot decide; some of that error cannot be removed with this representation, and it is worth estimating how much before spending more effort.

**Checklist: your answer should mention**
- [ ] ★ negation as the cause: slice evidence (0.616 against 0.093) and "not bad" (bad +0.778)
- [ ] the fix (bigrams) and that it was re-measured (0.036, 0.928)
- [ ] short tickets: supported (0.126 against 0.051), with an action
- [ ] ★ confidence gap: close calls 0.639 against decisive 0.031; route low confidence to a person
- [ ] typos hypothesis not supported (similar error rates, 10 rows): no action
- [ ] remaining errors are mixed-sentiment text or two-topic tickets that n-grams cannot resolve
- [ ] the report shape: finding, evidence, cause, action, expected effect

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
