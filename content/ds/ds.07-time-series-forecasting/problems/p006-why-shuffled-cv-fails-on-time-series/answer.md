## Model answer

In a time series neighbouring days are strongly correlated: today looks like yesterday and like the same weekday last week. With a random split, a test day has its
neighbours (the days before **and after** it) in the training set. A flexible model can then interpolate between them: it has effectively been shown the answer. In
the chapter the model with the same legitimate features scored an MAE of 16.10 under random 5-fold against 20.43 under a time split, about 21% better, without any
feature looking at the future.

That is a **leak in the split**, not in a feature. The features were computed from the past of each day, but the *training rows* include days that come after the
test rows, so the model's training information contains the future of the test rows. In a real forecast the days after the origin do not exist yet.

Autocorrelation also means the **effective sample size is small**: 1,000 highly autocorrelated days carry less independent information than 1,000 independent
rows, so a single split gives a noisy error estimate, and the test rows are not independent of each other either.

The honest scheme is a **rolling-origin backtest** (time-series cross-validation): train on the history up to an origin, forecast the next `h` steps, compare with what
happened, move the origin forward, repeat. Every training set ends before its test window, so each forecast could really have been made; many origins also give a spread
instead of one noisy number.

The 21% gain is dangerous because it is plausible: it looks like what a good model might achieve, nobody investigates it, and the model is then deployed on a future
that no neighbour will help.

**Checklist: your answer should mention**
- [ ] ★ neighbouring days are correlated, so a random fold sees the neighbours of its test days
- [ ] training rows after the test rows = the future is in the training data (interpolation)
- [ ] this is a leak in the split, not in the features
- [ ] the numbers 16.10 against 20.43 (about 21%) with the same model and features
- [ ] effective sample size is small / a single window is noisy
- [ ] ★ rolling origins: training always ends before the test window, many origins
- [ ] a plausible-looking gain is easy to believe and hard to notice

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
