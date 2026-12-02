## Model answer

The teammate is right about one thing: the **posterior** at each moment is a correct statement of belief given the data seen and the prior, and the fact that you decided to stop because of the data does not change that posterior (in Bayesian inference the stopping rule does not enter the likelihood). If you only want to report "given what we have seen, I believe the treatment is better with probability 0.96", peeking does not invalidate it.

But the team asks a different question: **"How often will we launch a change that actually does nothing?"** That is a long-run error rate of a *procedure* (watch every day, stop when P(better) > 95%), and for it the arithmetic of repeated looks applies, whatever the school. The simulation: with 5 looks 14.4% of null experiments are launched, with 10 looks 17.3%, with 20 looks 22.4%, against the "5%" the threshold suggests. Every extra look is another chance for the posterior probability to cross 95% by noise, and the looks use overlapping data, so the crossings are not independent but they keep arriving.

Even with **one** look the rule launches about 4.5-5% of null experiments: with a flat prior "P(better) > 95%" is practically a **one-sided 5% test** (P(better) ≈ 1 − one-sided p), so it launches about 5% of null changes by construction.

To control the launch error you must **design and check the rule**: choose a stricter threshold (or a boundary that depends on the look, like O'Brien-Fleming) and **verify it by simulating the null** with the same number of looks and the same stopping rule; or use a decision-theoretic rule on the **expected loss** with its own simulated error rates; or fix the horizon. A threshold like 99.9% may be needed for 20 looks.

The two schools answer different questions: the posterior says how strongly to believe the effect is positive given the data and prior; the error rate says how often a procedure launches noise. A team that is judged by the second should simulate it, whichever school it prefers.

**Checklist: your answer should mention**
- [ ] ★ the posterior is valid at each moment and optional stopping does not change it
- [ ] ★ the launch error of the procedure is a different question; it inflates (14.4%, 17.3%, 22.4%)
- [ ] one look with P > 95% is about a one-sided 5% test (about 5% of null launches)
- [ ] fix: stricter or look-dependent thresholds, verified by simulating the null; or fixed horizon
- [ ] a flat-prior posterior probability is close to 1 minus the one-sided p-value
- [ ] belief about the effect versus long-run error rate of a procedure

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
