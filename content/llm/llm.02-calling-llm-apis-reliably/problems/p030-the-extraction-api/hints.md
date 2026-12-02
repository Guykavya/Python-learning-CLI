## Hint 1

Start with the Pydantic models for the request (constraints on `text` and `user`) and the response; FastAPI then returns 422 for bad input by itself. In the endpoint, write the happy path first, then wrap `extract(...)` in a `try` with one `except` per row of the table. Which exceptions must be caught **before** their parent classes?

## Hint 2

```text
rid = f"req-{n:04d}";  if budget: budget.check(user, day, (len(SYSTEM_PROMPT) + len(text)) // 4 + 400)  except BudgetExceeded -> 429
try: result = extract(client, text, max_tokens=400)
except ExtractionFailed -> record its tokens; 502 | ContextLengthError -> 413 | DeadlineExceeded -> 504
       (AllProvidersFailed, RetriesExhausted) -> 503 | (AuthError, NotFoundError, BadRequestError) -> 500 without details
record the real usage; log; return the response
```
