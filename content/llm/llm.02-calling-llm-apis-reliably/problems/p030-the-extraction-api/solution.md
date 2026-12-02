## Approach

The endpoint reads as a table: each exception class maps to one status and one error code. `ContextLengthError` is a `BadRequestError`, so it must be caught first, or a too-long document would be reported as "misconfigured". The budget is checked with a worst-case estimate before the call and charged with the real tokens after it, on success and on invalid output alike. Misconfiguration is reported with a generic message: the details belong in the server's logs, never in a response.

## Code

See `reference.py` of this problem (the endpoint is about 60 lines after the given library).

## Cost

One extraction (one to three model calls) per request.

## Another way

Add the chapter's extensions: a `Retry-After` header on 429 and 503 responses, the ledger of p029 behind the endpoint, a streaming endpoint for free text (not for JSON), and a circuit-breaker status in `/health`.
