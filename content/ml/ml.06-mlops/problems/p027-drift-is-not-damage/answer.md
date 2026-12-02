## Model answer

**1. Row 2: covariate drift without damage.** The distribution of the **inputs** changed (spend is 25% higher, more customers are
premium), so the input monitor correctly fires. But the rule that links inputs to churn, `P(churn | x)`, is the same, and this model
hardly uses spend, so the quality is unchanged (AUC 0.690 against 0.687). An alert means **risk**, not proof of harm. The first
response is to **investigate**, in order: is it a data bug (a unit change, a new default value, a broken join) rather than real
customers; which features and which segment moved; and how much harm it does (replay recent data with whatever labels exist, compare with a
shadow model). Retraining blindly is not the first reflex; it comes after the investigation, and goes through the promotion gate on a
holdout from today's world.

**2. Row 3: concept drift.** The inputs look exactly as in training (PSI about 0.003) but the **relationship** between inputs and
outcome changed: tickets stopped predicting churn. An input monitor only looks at `P(x)`, so it cannot see a change in
`P(y | x)`; the AUC fell from 0.687 to 0.592. Only the **outcomes** reveal it.

**3. Delayed labels.** A customer who will leave in week three is not known to have churned until then, so a live AUC is always about a
month old: the model can be wrong for weeks before anyone knows. So add **performance monitoring as labels arrive** (a weekly AUC on
the cohort whose outcome is now known, by cohort week), keep a delayed-label dashboard, and until labels arrive rely on proxies
(score distribution, business metrics such as offers accepted, agreement with a shadow model). The input monitor stays: it is the early
warning that works without labels.

**4. Why monitor the scores.** The score is the model's output, a single number summarising all the inputs the way the model uses them.
A shift in the score distribution says that the **model's behaviour** changed, even when no single feature looks alarming (several
small shifts that add up), and it is cheap and needs no labels. It is also less noisy than watching dozens of features. It cannot tell
you whether the new behaviour is **right**: in row 3 the score PSI is 0.004 while the AUC fell, so score drift is no substitute for
outcomes; and in row 2 the inputs moved while the scores did not (0.004), which is why it is a second opinion, not the only one.

**Checklist: your answer should mention**
- [ ] ★ row 2 is **covariate drift**: inputs changed, `P(y | x)` did not, the model barely uses spend
- [ ] an alert means risk, not harm: investigate (data bug, which features, harm) before retraining
- [ ] ★ row 3 is **concept drift**: the input-outcome relationship changed; input monitors cannot see it
- [ ] labels arrive late: add performance tracking by cohort as labels arrive, plus proxies
- [ ] scores are a cheap, label-free summary of model behaviour, but they do not prove correctness

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
