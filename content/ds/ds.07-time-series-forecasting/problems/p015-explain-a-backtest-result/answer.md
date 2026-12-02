## Model answer

**Against seasonal naive.** Yes: skill +0.273 with a 95% interval [+0.201, +0.342]. The whole interval is above 0, so a gain of at least 20% is unlikely to be luck on these
32 origins. The point estimate alone would not say how large the uncertainty is; the interval does (the true gain could be about 20% or about 34%). Verdict: *beats* seasonal naive.

**Against the best simple forecaster.** The best baseline here is the 4-week seasonal average (MAE 26.41; plain seasonal naive is worse because it copies one-off promotion
spikes). Holt-Winters beats it too: skill +0.139 [+0.089, +0.190], also entirely above 0. Beating only a weak baseline would prove little, so this second verdict is the one that
matters. (The seasonal naive + drift forecast, by contrast, is "not distinguishable" from seasonal naive: [−0.007, +0.002] contains 0.)

**Why origins, and why the same ones.** Forecasts inside one origin share the same history and are strongly correlated, so the independent unit is the origin; resampling days would
make the interval far too narrow. A paired comparison on identical origins removes the "easy or hard origin" luck that both models share; different origins would add noise and bias.

**Window.** The expanding window (22.73) is as good as sliding 540 and 365 days (22.82, 22.84), and the shortest, 240 days, is clearly worse (23.87, bias +1.29). Holt-Winters
already forgets the distant past by itself (exponential discounting and a damped trend), and a short window throws away data the seasonal states need. A sliding window helps
models that cannot forget (regressions, trees, ARIMA with constant coefficients) after a regime change; the experiment tells you which kind of model you have.

**Before shipping**, ask for: the error **by horizon** (does it win at step 1 and at step 14?), the **worst origins** and the spread across origins, the bias over time (the chapter's
tracking signal shows this model drifting too high after the slowdown of day 1,100), the protocol written down, and whether any tuning used the backtest (a sealed final period).

**Checklist: your answer should mention**
- [ ] ★ skill +0.273 with an interval entirely above 0: beats seasonal naive
- [ ] the interval shows the size of the uncertainty, which the point estimate hides
- [ ] ★ the best simple baseline (seasonal average) is the fair test; HW beats it too (+0.139)
- [ ] origins are the unit of independence; resample origins, not days
- [ ] a paired comparison needs identical origins for every model
- [ ] windows: no gain, 240 days worse; HW forgets by itself; windows help models that cannot forget
- [ ] asks for error by horizon, worst origins, drift/bias over time, protocol and tuning discipline

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
