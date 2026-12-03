## Model answer

**What happened.** Pinning protects you from *your own* changes: a pinned id changes only when you change it, in a commit. It does not always protect you from the provider's. A provider *can* adjust behaviour, safety filters or serving hardware behind a name that stays the same, and you may not be told. Whether and how a particular provider does this is written in its own documentation and deprecation policy, so read it for the model you use; this is the reason to treat a name as a claim to verify, not a guarantee. This is a **silent change**: the id stayed the same, but the model behind it is not the one you tested. In this story it costs less and answers faster (a cheaper variant being served would explain that pattern), which is why every number you were watching looks better.

**Why the dashboard is green.** Errors and latency describe the *plumbing*, not the *answers*. The model keeps returning HTTP 200 with fluent text, so only **quality signals** can see the problem: the citation rate, the refusal rate, and a correctness check against known answers. The chapter's alert `citations_dropped` (below 0.90) would fire; a plain error-rate alert would stay silent.

**What to have in place.**
- **Pin versions** in configuration and record the exact version with every request, so that every metric can be **compared by version label** (and a change of label is visible).
- Run the **golden set nightly** against the live configuration: a fixed list of questions with known answers. On the day of the change it shows correctness, citation rate and wrong refusals falling at once (the chapter's simulation: correct 0.84 to 0.66, wrong refusals 0.08 to 0.46). It is the same set you used as the release gate, so you can compare like with like.
- Keep a **rollback path**: the previous pinned version stays available (or a second provider), and switching is one command, not a deploy.

**On Tuesday morning.** Check your own changes first (deploys, prompt, index, config). If none, compare the golden-set result with last night's and look at the per-version metrics: same id, different behaviour means the provider changed. Roll back to a sibling version, open a case with the provider, and add the failing questions to the golden set.

**Checklist: your answer should mention**
- [ ] ★ **silent change**: the provider changed the model behind the same pinned id, unannounced
- [ ] errors, latency and cost watch the plumbing; only quality signals (citation rate) see it
- [ ] **pin versions** (and record the version on every request), because a name is not a guarantee
- [ ] ★ **golden set nightly**: a scheduled check against the live model that catches a change nobody announced
- [ ] **compare by version label**: metrics split by model version, so that a change shows as a step
- [ ] **rollback path**: the old version or a fallback provider, one command away
- [ ] Tuesday: rule out your own changes first, then compare golden-set results and per-version metrics

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
