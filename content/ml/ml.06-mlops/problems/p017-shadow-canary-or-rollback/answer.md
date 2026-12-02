## Model answer

**Case A: shadow.** The model scores a copy of every live request and the answers are only logged. It protects against everything an
offline gate cannot see: crashes on unexpected inputs, latency under real load, a different input schema in production. Nobody is
affected because no customer receives its answer. I wait for: zero errors, latency inside the limit, and an agreement rate with the
champion that matches what the offline comparison predicted (about the same decisions on most requests, and differences that look
sensible when I read a sample).

**Case B: canary.** Shadow cannot give outcomes, because nobody acts on the new model's answers. Send a small, sticky share (5%) of
customers to it. The damage is bounded to that slice, and the other 95% are the control group. It protects against a model that is
fine technically but worse in effect. I wait for guardrails that I can read at once (errors, latency, the distribution of scores and
offers), and for the **outcome** comparison only when enough labelled outcomes have arrived, with an interval. Then widen the canary
in steps (5%, 25%, 50%, 100%).

**Case C: rollback.** A 60-fold jump in errors is a hard failure and needs no more evidence. Move the alias (or switch the traffic)
back to the previous version immediately, then investigate. It protects customers from continuing damage. The previous model folder or
alias target must still exist: keeping it is part of the release plan. After the rollback I find the cause, fix it and release again
through shadow and canary.

**Why the canary split uses the customer id.** A hash of the id (with a salt) gives the same answer for the same customer on every
request and every server, so one person never sees two behaviours; it is reproducible, so the groups can be analysed later; and it is
nested, so 25% contains the original 5%. A random choice per request breaks all three.

**Why not judge on day one's AUC.** A 5% slice of one day is a few hundred customers, and churn labels arrive late (most churners have
not churned yet), so the day-one AUC is mostly noise and survivorship. Decide beforehand which guardrails roll back at once and which
numbers wait for enough outcomes.

**Checklist: your answer should mention**
- [ ] ★ A: shadow; protects against crashes and latency under real traffic; no customer affected
- [ ] ★ B: canary; a small, bounded, sticky slice of customers, with the rest as control
- [ ] ★ C: rollback at once: a hard failure needs no more evidence; the old version must still exist
- [ ] the split uses a salted hash of the customer id: sticky, reproducible, nested
- [ ] day-one canary results are noisy and labels late: guardrails first, outcomes later with an interval

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
