# Fix the fallback client

Chapter section 3.4. This problem is the module's `fix` assessment. A `FallbackClient` tries providers in order: if the primary is **unavailable** it uses the next one. `starter.py` contains the given error classes and `CircuitBreaker`, and a `FallbackClient` with **three bugs**. Fix them without rewriting the class.

What it must do:

- `providers` is a list of `(name, client)`; each has its own `CircuitBreaker(clock, failure_threshold, reset_after_s)`;
- for each provider in order: if its breaker does **not** allow calls, log `(name, "skipped: circuit open")`, record `(name, ServerError("circuit open, provider skipped"))` in the list of errors and go on to the next;
- call `client.complete(messages, **kwargs)`; on success record a success on the breaker, log `(name, "ok")` and return the result;
- fall back **only** on provider trouble or a too-small window: `RetriesExhausted`, `DeadlineExceeded` and `ContextLengthError`. The first two count as a breaker failure; the context error does not (the provider is healthy). Log `(name, f"failed: {type(err).__name__}")` and keep `(name, err)`;
- any other error (a `BadRequestError`, `AuthError`, `NotFoundError`: **our own mistakes**) must propagate at once: the next provider would reject the same request, and falling back would hide the bug;
- if every provider failed or was skipped, raise `AllProvidersFailed(errors)` with **all** the `(name, error)` pairs, in order.
