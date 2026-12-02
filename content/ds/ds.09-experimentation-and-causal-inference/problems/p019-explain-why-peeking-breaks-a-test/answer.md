## Model answer

A p-value of 0.05 is a promise about **one planned look**: if there is no effect, a fixed-horizon test declares a winner in 5% of experiments. The test statistic wanders as data accumulate, and every extra look is another chance for it to cross the line. Looking daily for 21 days and stopping at the first "significant" result is a form of **multiple testing** on overlapping data, so the promise no longer holds: the chapter's simulation of A/A tests (no effect) gives 5.2% with one look, 8.5% with two, 13.9% with five, 19.2% with ten and 24.8% with twenty looks. Day 9 of a 21-day test is one of many possible looks: the "5% significant result" is, in truth, one that appears **about a quarter of the time** by luck alone. A win seen on day 9 is therefore weak evidence.

Stopping on a win also **overestimates the effect**: you stop when noise happens to favour you, so the estimate at the stopping time is biased upwards even when the effect is real.

Two honest ways to monitor: (1) a **group-sequential design** fixed in advance, with a stricter threshold at each look: O'Brien-Fleming (4.57 at the first of five looks, falling to 2.04 at the last) keeps the false-positive rate at 4.9% and almost all the power (0.79 against 0.80), at the cost of a slightly larger maximum sample; Pocock stops earlier on average but loses power (0.71). (2) **Always-valid inference** (mSPRT), which can be watched all day and stays within 5% (2.8% in the simulation), but needs more data: at the sample where the fixed test has 80% power it has detected the effect in only 56% of runs. The simplest option is a **fixed horizon**: run the planned 21 days, look once. Looking is allowed for **monitoring** problems (sample ratio mismatch, crashes, latency, harm to a guardrail), not for deciding the primary metric.

Now: do not claim the day-9 result. Keep a holdout (or keep the test running to the plan if it is still running), analyse at the end with the pre-registered rule, and report the effect with its interval. If it is already shipped, check the sample ratio and guardrails, and measure the effect on the holdout or with a before/after design with its caveats.

**Checklist: your answer should mention**
- [ ] ★ a p-value promises a 5% false-positive rate for one planned look
- [ ] ★ repeated looks = multiple testing; the rate grows with the looks (5.2% to 24.8%)
- [ ] a day-9 "win" can easily be luck (roughly 14-25% of A/A tests cross at some look)
- [ ] stopping on a win overestimates the effect
- [ ] two honest options with their costs: O'Brien-Fleming and mSPRT; or a fixed horizon
- [ ] looking is fine for monitoring (SRM, guardrails, harm), not for deciding the primary metric
- [ ] a concrete next step for the shipped change (holdout, planned analysis, report an interval)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
