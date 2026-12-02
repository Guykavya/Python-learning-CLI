## Model answer

**What the mean hides.** Latency is skewed: most requests are fast and a few are very slow. With 90 requests at 0.1 s and 10 at 5.0 s the mean is `(90 x 0.1 + 10 x 5.0) / 100 = 0.59 s`, a number **no user ever experienced**: everybody waited either 0.1 s or 5 s. The **p50** is 0.1 s (the typical user is happy) and the **p95** is 5.0 s: one user in ten waits 50 times longer than the typical request, and the mean looks tolerable. This long right side of the distribution is the **tail latency**, and the mean is pulled up a little by it while saying nothing about it.

**Who the p99 user is.** The p99 is the experience of the unlucky one request in a hundred. That user is not an outlier to ignore: a customer who sends many requests will meet the slow ones regularly (at 100 requests a day, a 1 % tail is almost every day), and heavy users are often your best customers. Service level objectives are therefore written as "p95 under 2 s" or "p99 under 5 s", not as a mean.

**Why percentiles cannot be averaged.** A percentile of a window is a property of **that window's values**. Suppose hour A had 1,000 requests with a p95 of 0.2 s and hour B had 10 requests with a p95 of 8 s. The average of the two p95s is 4.1 s, which describes neither hour nor the day: the day's p95 is almost certainly close to 0.2 s, because 99 % of the requests were in hour A. The mean of a percentile ignores how many requests each window had. To get a day's percentile, **merge the raw values** (or the histogram buckets, which add up) and compute the percentile of the merged data.

**What to alert on.** Alert on the **p95 and p99** (and the error rate, cost per 1,000 requests and citation rate), compared with a threshold from the SLO, over a window with a **minimum number of requests**, since the p99 of 20 requests is just the maximum.

**Checklist: your answer should mention**
- [ ] **tail latency**: the slow few that decide how the service feels
- [ ] ★ **mean pulled by outliers / hides them**: 0.59 s describes nobody; the p50 and p95 differ by a factor of 50
- [ ] ★ **do not average percentiles across windows**: merge the data or the histogram buckets, then take the percentile
- [ ] the **p99 user**: heavy users meet the slow tail often; SLOs are written as percentiles
- [ ] **alert on p95/p99**, with a minimum number of requests, not on the mean

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
