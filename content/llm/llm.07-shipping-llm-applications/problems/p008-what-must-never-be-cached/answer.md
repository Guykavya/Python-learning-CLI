## Model answer

**A cache repeats whatever it was given, with full confidence.** It does not know who asked, which model answered, or whether the answer was a good one. So correctness has to be built into two places: the **key** (when may an old answer be reused?) and the decision to **store** (is this answer worth reusing at all?).

**Personal answers need a scope.** "Your order O-1001 has shipped" is true for Ana and a data leak for anyone else who types the same words. A key made only of the question would serve Ana's answer to Ben. Either do not cache personal answers across users, or put the **scope** in the key (`user:ana`, versus `public` for answers that are the same for everyone). Only `public` answers are shared.

**Degraded answers poison the cache.** During an outage the fallback model answers: cheaper, worse, maybe more refusals. If that answer is stored under the primary model's key, the cache keeps serving it for hours *after* the provider has recovered, so the incident outlasts the outage: the cache is **poisoned**. The same holds for an apology or a refusal that was caused by an *error* rather than by the documents. Our pipeline refuses to cache anything with `fallback=True`, and never caches a failure.

**Versions belong in the key.** A new model, a new prompt or a re-built index changes what the right answer is. If the model id, prompt version and **index version** are in the key, the old entries are simply never found again; nothing has to be deleted, and a regression in the new model cannot hide behind cached answers of the old one.

**A TTL is a safety net, not a correctness mechanism.** It limits how long a stale answer can live (a changed policy, a price), but a day is a very long time to serve a wrong answer, and it protects against nothing that the key and the store decision got wrong: another user's answer is wrong from the first second.

**Checklist: your answer should mention**
- [ ] a cache repeats what it was given: correctness lives in the **key** and the **decision to store**
- [ ] ★ **scope in the key**: personal answers are keyed by user or not cached; only public answers are shared
- [ ] **versions in the key**: model id, prompt version and index version, so that a change makes old entries unreachable
- [ ] **do not cache degraded answers**: fallback-model answers and error-caused refusals poison the cache after the incident
- [ ] ★ **TTL is not correctness**: it bounds staleness but fixes nothing that the key or the decision to store got wrong

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
