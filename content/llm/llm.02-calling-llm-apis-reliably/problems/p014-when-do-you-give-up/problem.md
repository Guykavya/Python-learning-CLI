# When do you give up?

Chapter section 3. There is no single right retry policy: it depends on who is waiting, what a failure costs and what a repeated call does. For each scenario below choose **max attempts**, a **deadline** for the whole call, and a **fallback**, and justify them.

1. **A chat assistant** in a support widget: a customer is watching a spinner.
2. **A nightly batch** that summarises 10,000 support tickets; results are needed by 7 a.m.; the provider often returns 429 at night because other customers run batches too.
3. **An assistant that books a refund** through the company's payment API after the model has decided the amount (the model call itself is a normal API call; the refund is a side effect).

The chapter's facts you may use: the client retries 429/5xx/timeouts with full jitter and honours `Retry-After`; a timed-out call **may still have been processed** and billed; a fallback to a larger model changes the cost; a circuit breaker skips a provider that keeps failing.

Write your answer in `answer.md` (about 300 to 400 words), one paragraph per scenario plus one sentence on what all three have in common.
