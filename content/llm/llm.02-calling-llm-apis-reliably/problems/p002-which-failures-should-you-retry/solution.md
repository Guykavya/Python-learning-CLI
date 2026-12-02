## Walk-through

| case | branch taken | class | retryable |
|---|---|---|---|
| 400 bad max_tokens | `status in (400, 413, 422)` | BadRequestError | no |
| 400 too long | `status == 400 and "too long" in message` | ContextLengthError | no |
| 401, 403 | `status in (401, 403)` | AuthError | no |
| 404 | `status == 404` | NotFoundError | no |
| 413 | `status in (400, 413, 422)` | BadRequestError | no |
| 429 | `status == 429` | RateLimitError | yes |
| 500, 503, 529 | `status >= 500` | ServerError | yes |
| 200 garbage | built directly | MalformedResponse | yes |

## The lesson

A 401 is **our** bug (a wrong key): the same request fails again, so retrying only delays the error and hides it. A 400 "too long" is not retryable either, but a model with a bigger window may work (the fallback chain of section 3.4). A 200 with garbage is a failure that looks like success: a proxy page or a broken body, worth another try. Exact codes differ between providers: keep the mapping in one function.
