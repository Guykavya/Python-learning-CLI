## Model answer

**1. Chat assistant.** The user is waiting, so the **deadline** is the main limit: a few seconds (for example 8 to 10 s in total) with a short per-attempt timeout (3 to 5 s) and at most 2 to 3 attempts. Honour `Retry-After` only if it fits the deadline; otherwise stop at once. Fallback: a second model or provider behind a circuit breaker (so an outage does not cost every user a full timeout), and finally an honest message ("the assistant is busy, try again") instead of a spinner that never ends. Streaming shows the first words early but does not change these limits.

**2. Nightly batch.** Nobody is watching a single call, so retries can be **patient**: more attempts (6 to 10), long waits with full jitter, a long per-call deadline (minutes), and always honour `Retry-After`. The real limit is the **batch** deadline (7 a.m.) and the **budget**: use a client-side rate limiter (token bucket) to stay under the provider's limit instead of fighting 429s, process in a queue, record failures and retry them at the end, and stop if the error rate shows an outage. A fallback to a more expensive model must respect the cost budget.

**3. Refund booking.** Two different calls. The **model** call can be retried like any other (it has no side effect), within a deadline. The **refund** must not be retried blindly: a timeout does not mean it did not happen, so retrying could pay twice. Use an **idempotency key** (the same key for every retry, so the payment API performs the refund at most once), check the status before retrying, and if in doubt hand over to a human. Validate the amount in code before any refund; never retry on a 4xx.

**In common:** retry only what can succeed (never 400/401/404), bound **both** the attempts and the total time, decide the fallback in advance, and log every attempt so the cost of retries is visible.

**Checklist: your answer should mention**
- [ ] ★ **user-facing deadline short** (a few seconds), few attempts, an honest fallback message
- [ ] ★ **batch can wait longer**: more attempts, long jittered waits, honour Retry-After, rate limiting
- [ ] ★ **idempotency before retrying side effects**: a timed-out call may have happened
- [ ] a **budget** (cost or batch time) limits retries and fallbacks to bigger models
- [ ] never retry permanent errors; log attempts

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
