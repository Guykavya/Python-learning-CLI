# Problem plan: swe.07 Auth, API design and security (35 problems)

Rules: [README.md](README.md) (shared rules R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style. Ids `swe.07.p001`…`p035`.

**Mix:** 12 drill, 13 applied, 7 deep, 3 challenge. **Kinds:** 26 code, 6 trace, 3 explain.
**assessment:** explain = p033, trace = p013, fix = p023, build = p035.
**★ core set:** p003, p006, p009, p011, p013, p019, p021, p023, p024, p026, p028, p032, p033, p035 (outcomes: stop a user reading another user's data **and test it**; a payment-style endpoint safe to call twice).

**Testing notes**
- Web problems use **FastAPI** like the chapter (`build_app(...)` returning an app; `TestClient`). The chapter's helpers (`b64u`, `b64u_decode`, the fixed-clock pattern of Ch. 3 "Try it: a fixed clock") go into `conftest.py` where the learner does not write them.
- **Time is always injected** (`now: float` or a `clock()` callable): token expiry, session timeouts, rate limits and TOTP are tested at exact boundaries without sleeping.
- **Password hashing cost:** tests pass small scrypt parameters (`n=2**10, r=8, p=1`, ~1 MB, < 5 ms) so 50 hashes stay fast; one test checks the module's *default* `N` is ≥ 2**14 without hashing with it.
- **Known-answer tests** where a standard exists: PKCE S256 from RFC 7636 appendix B (`dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk` → `E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM`), TOTP from RFC 6238 appendix B (SHA-1 key `b"12345678901234567890"`, T = 59 → `94287082` with 8 digits), HOTP from RFC 4226 appendix D. Re-check each vector by running the reference when writing.
- "Two-actor" problems create users Asha and Ravi in the test, each with their own client/token (Ch. 8.4).
- Never real outgoing requests: SSRF checks take an injected `resolve(host) -> list[str]`.

## A. Threats and words (Ch. 1)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Name the threat ✅ | drill | trace | `⚠ HAND-TRACE` 8 short scenarios (Ch. "Try it: name the threat"); write the STRIDE letter for each, one per line | Answer format example uses placeholder numbers (1: X, 1: T...), and scenarios 2 (E or T) and 7 (T or I) are arguable; the statement should say which wins. | Exact all-or-nothing line match; accept a short reason per line, or add a second set of scenarios as a retry. |
| 2 | Authentication is not authorisation ✅ | drill | explain | define both, identification and accountability, with one endpoint example each; the six questions of Ch. 1.4; checklist | Model answer is long (about 400 words) against a 150-300 word brief; the checklist words are advice only, with no scoring rubric. | Prose, table or per-endpoint example all work; optional harder task: apply the six questions to one endpoint of the learner's own project. |

## B. Passwords (Ch. 2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 3 | A password module ✅ | drill | code | `hash_password(pw, n=, r=, p=)` with `hashlib.scrypt`, random 16-byte salt, self-describing string `scrypt$n$r$p$salt$hash`; `verify_password` with `hmac.compare_digest`; wrong password, tampered string, unicode password | Strong suite (format, salt, tamper, unicode, constant time, default N); only one bare assert. Add a check that verify works after parameters change (n differs from default). | Self-describing format fixed by tests; a pbkdf2 variant or optional pepper argument would add a harder level. |
| 4 | Upgrade the cost on login ✅ | applied | code | `needs_rehash(stored)` and `verify_and_upgrade(pw, stored) -> (ok, new_stored_or_None)` (Ch. 2.2, "Try it: the cost upgrade"); old cost upgraded only after a correct password | Parameter-by-parameter rehash tests are clear and messaged; add one test that a hash with a stronger r or p than current is left alone. | Works for any parameter set; optional variant: upgrade from another algorithm (pbkdf2) to scrypt behind the same API. |
| 5 | A modern password policy ✅ | drill | code | `check_password_policy(pw, username)` → list of problems: length < 12, in a given breached list, contains the username, all one character; **no** composition rules (Ch. 2.4); a long passphrase passes | Boundaries, unicode length and breached list are covered with messages; 'several problems in order' pins one message order that the statement should state. | Accepts any breached list container; stretch: reject keyboard runs or the site name, not only a repeated character. |
| 6 | A login that does not reveal accounts ✅ | applied | code | `login(users, username, password, verify)`: same error for unknown user and wrong password, and `verify` is still called once with a dummy hash for an unknown user (the test counts calls) so timing does not leak (Ch. 2.5) | Counts hash calls to prove equal cost for unknown users, which is good; no test that failure text is identical in both paths beyond the status field. | Any dummy-hash trick costing one scrypt call passes; say that a precomputed dummy hash is as valid as hashing on the fly. |
| 7 | Reset tokens ✅ | applied | code | `ResetTokens(clock)`: `issue(user) -> token` (random, `secrets`), stores only the SHA-256, expires after 15 min, single use, a new token cancels the old one (Ch. 2.6) | 3/21 asserts bare; One-time use and expiry boundary are covered; 'only the hash is stored' inspects internals and may reject a valid storage design. | Token format free beyond shape; dict, SQLite or class storage all pass; optional: rate-limit token requests per user. |
| 8 | Why not just encrypt passwords? ✅ | drill | explain | key theft reveals every password; hashing is one-way; slow hash vs fast hash; salt vs pepper (Ch. "Try it: why not just encrypt passwords?"); checklist | Model answer is the only guide; no rubric for the points (reversible, key custody, breach impact, reset flow). | Bullets or essay both fine; optional harder variant: compare scrypt, bcrypt and argon2 choices. |

## C. Sessions (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 9 | A server-side session store ✅ | applied | code | `SessionStore(clock, idle=30*60, absolute=8*3600)`: `create`, `get` (slides the idle timer), `rotate(old_sid)` at login (fixation, Ch. 3.3), `destroy`; ids from `secrets.token_urlsafe(32)`; boundaries tested exactly | Boundary tests for idle and absolute limits are good; bare asserts on store.get hide which timer failed. | Injected clock lets any data structure work; stretch: cap sessions per user or log out all sessions of one user. |
| 10 | Keep secrets out of the logs ✅ | drill | code | a `logging.Filter` that masks `password`, `token`, `authorization`, `api_key` values in dict args and `key=value` text; the message is still logged (Ch. 15.6, "Try it: the logged password"); tests with `caplog` | 1/21 asserts bare; Covers dict, list, tuple and caplog shapes; check values with quotes or spaces (password="a b"), which are not tested. | Redactor can be a Filter or Formatter; optional: configurable secret-name list. |

## D. Tokens and JWT (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 11 | A JWT by hand ✅ | drill | code | `sign(payload, key)` and `verify(token, key)` for HS256 with base64url without padding (Ch. 4.1); a changed payload, a changed header, a wrong key and a token with two dots missing all raise `InvalidToken` | Known-answer and PyJWT interop tests plus alg none, unicode and tampering are thorough; just one bare assert (twin != sig). | Hand-rolled and library-assisted designs both pass; challenge: reject duplicate header keys or oversized tokens. |
| 12 | Claims that must be checked ✅ | applied | code | `check_claims(claims, now, issuer, audience, leeway=30)`: `exp`, `nbf`, `iss`, `aud` (string or list), required `sub`; each failure named in the exception | Validation order matters (first failing reason is returned); two bare asserts hide exp-vs-nbf ordering, and the statement does not say which reason wins when two fail. | Allow any check order when only one claim is bad; optional: per-claim leeway and several accepted audiences. |
| 13 | What is wrong with this token? ✅ | deep | trace | `assessment = "trace"`. `⚠ HAND-TRACE` 6 tokens shown decoded (alg `none`, `exp` in the past, `aud` of another service, HS256 signed with the public key, a `kid` path, a valid one) against the chapter's `verify` (Ch. 4.3, "Try it: what is wrong with this token?"); write which check rejects each, or `accepted` | Output matches running the verifier (machine-checked, 6 lines); each token isolates one check. | Exact line match; ask for the fix as well as the rejecting check as a second level. |
| 14 | Refresh tokens that detect theft ✅ | deep | code | `RefreshStore`: `issue(user)`, `rotate(token)` returns a new pair and retires the old token; reusing a retired token raises `TokenReuse` **and revokes the whole family** (Ch. 4.4) | 1/11 asserts bare; Reuse detection and family revocation tested; add a test for two parallel rotations of the same token (race) and a retry grace window. | Only the public API is tested, so any storage passes; stretch: idempotent rotation for client retries. |

## E. OAuth2 and OpenID Connect (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 15 | PKCE by hand ✅ | drill | code | `make_verifier()` (43–128 chars from the allowed set) and `challenge_for(verifier)` (S256, base64url, no padding); RFC 7636 test vector | RFC 7636 vector and 42/129 length boundaries are covered; one bare assert (different verifiers differ). | hashlib/base64 or library helpers pass; optional: also support the plain method and explain why S256 is preferred. |
| 16 | Fix the sloppy redirect check ✅ | applied | code | the authorisation server accepts `redirect_uri.startswith(registered)`; `https://app.example.com.evil.net/cb` and `https://app.example.com/cb/../x` get through; exact match against the registered list (Ch. "Try it: the sloppy redirect check") | Hole cases (userinfo, suffix, query, subdomain) are covered; bare asserts on unknown client statuses and the redirect URL; messages should say which hole each URI represents. | Exact match is the intended fix but a parsed-component comparison also passes; optional level: loopback port wildcard for native apps. |
| 17 | The authorisation code flow, in order ✅ | drill | trace | `⚠ HAND-TRACE` the chapter's in-process flow (Ch. 5.3); write the 8 messages in order: who sends what to whom (`state`, `code_challenge`, `code`, `code_verifier`, token) | Output matches running the model (machine-checked, 8 lines). | Exact line match; a variant with one missing step (no state or wrong verifier) asking for the failing line would add depth. |

## F. API keys, one-time codes, webhooks (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 18 | API keys done right ✅ | applied | code | `ApiKeys`: `create(owner) -> "pk_" + prefix + "_" + secret` shown once, store prefix + SHA-256 only, `check(key)` finds by prefix and compares in constant time, `revoke`; the stored data never contains the secret | Hash-only storage and revocation covered; bare asserts on dump inspection and check results. | Any hash (SHA-256 intended) passes; optional: scopes or expiry per key. |
| 19 | TOTP with replay protection ✅ | applied | code | `hotp`, `totp(key, at, step=30, digits=6)`, `verify_totp(key, code, now, last_step)` accepting ±1 step and rejecting a step ≤ `last_step` (Ch. 6.3, "Try it: the TOTP replay"); RFC 4226/6238 vectors | RFC 4226 and 6238 vectors plus replay tested; 4 bare asserts, and the policy 'older code after a newer one is refused' should be stated in the problem text. | Window size and counter storage free; stretch: return the matched slot for resynchronisation. |
| 20 | Verify a signed webhook ✅ | applied | code | `receive(body: bytes, ts, signature, now, secret)`: HMAC-SHA256 over `f"{ts}.".encode() + body`, 5-minute tolerance, compare in constant time; re-serialising the JSON breaks the signature (test sends bytes with odd spacing) | Both time directions, constant-time and reserialised JSON are tested; the statement should say bytes, not dicts, are signed; 4 bare asserts. | Signature header format is pinned; accept a list of secrets for rotation as an optional extension. |

## G. Authorisation and IDOR (Ch. 7–8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 21 | One policy function, deny by default ✅ | applied | code | `can(user, action, order)` (Ch. 7.3): owners read/cancel their own pending orders, support reads all, admins refund; anonymous and unknown actions → `False`; a table of 20 cases | 2/5 asserts bare; Only 5 asserts in 4 tests for a policy table; add a role x action x state table test so a typo in one cell is caught. | Policy may be dict, if-chain or table; stretch: team-scoped roles without changing callers. |
| 22 | 401, 403 or 404? ✅ | drill | trace | `⚠ HAND-TRACE` 6 requests (no token, bad token, another user's order, admin route as a user, a missing order, own order); write the status each should get (Ch. 7.5, "Try it: the 403 that leaks") | Needs fastapi, so I could not re-run the program; the expected output is unverified by me. | Exact line match; a variant asking learners to choose 403 or 404 and justify would add depth. |
| 23 | Fix the IDOR ✅ | applied | code | `assessment = "fix"`. `GET/PATCH/DELETE /notes/{id}` load by id only, so Ravi can read and delete Asha's notes; fix by scoping the query to the owner and returning 404 (Ch. 8.3); tests act as both users | IDOR fix covers read, update, delete, list and anonymous; 6 bare asserts on .json() and status hide which endpoint leaked; add messages per endpoint. | Any fix (WHERE owner clause, dependency, helper) passes; second level: centralise ownership in one helper. |
| 24 | The two-actor test ✅ | challenge | code | Outcome 1, the test half. The learner writes `check_isolation(make_client) -> list[str]` (Ch. 8.4): problems found; the test runs it against the secure app (must return `[]`) and against 3 apps with one hole each (read, update, list) — each hole must be reported | Clean two-actor suite with messages; add a case where only one HTTP method leaks. | Checker may use any method list; stretch: discover routes from app.routes automatically. |

## H. API design and pagination (Ch. 9–10)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 25 | Status codes that mean something ✅ | drill | trace | `⚠ HAND-TRACE` 8 situations (created, accepted for later, validation error, conflict, gone, precondition failed, rate limited, unhandled bug); write the status code (Ch. "Try it: status codes") | Needs fastapi, so the 10 expected lines are not re-run by me; run once to confirm. | Exact line match; allow status-only first, then detail text. |
| 26 | Keyset pagination with an opaque cursor ✅ | deep | code | `page_after(rows, cursor, limit)` ordered by `(created, id)`; `encode_cursor`/`decode_cursor` (base64url JSON); a tampered cursor → `ValueError` (400); inserting a new row between pages does not repeat or skip any row (offset would) | Round-trip, tamper and full-walk tests are strong; 7 bare asserts hide which page broke; add a test for equal sort keys. | Cursor encoding free apart from url-safe base64; stretch: previous-page cursor or multi-column keyset. |
| 27 | Sort and filter by allow-list ✅ | drill | code | `parse_listing(params)`: `sort` from `{"created", "-created", "total"}`, `status` from an enum, `limit` 1..100; anything else → a 400 error listing what is allowed (Ch. 10.4, "Try it: the sort oracle") | Allow-list cases covered; 6 bare asserts on parse results; sort direction (-field) and repeated parameters are not tested. | Allow-lists may be sets, dicts or enums; rejecting unknown parameters is a pinned policy that the statement should name. |

## I. Rate limiting (Ch. 11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 28 | A token bucket with `Retry-After` ✅ | applied | code | `TokenBucket(capacity, rate, clock)`: `take()` → `(allowed, retry_after_seconds)`; burst up to capacity, refill rate exact, `Retry-After` rounded **up**; a FastAPI dependency returns 429 with the header | Time injected, ceil rounding and 429 header tested; 7 bare asserts on take() tuples. | Any lazy-refill bucket passes; optional: per-key buckets or sliding-window comparison. |
| 29 | The boundary burst ✅ | deep | trace | `⚠ HAND-TRACE` limit 5 per 10 s; requests at given times around a window edge; write allowed/denied for fixed window, sliding log and token bucket (Ch. 11.2, "Try it: the boundary burst") | Output matches running the three limiters (machine-checked, 12 lines). | Exact line match; add a question asking the maximum burst for each limiter. |
| 30 | Which IP is the client? ✅ | deep | code | `client_ip(remote_addr, x_forwarded_for, trusted_proxies=1)`: take the right entry counting from the right; a spoofed left-most value is ignored; no proxies trusted → `remote_addr` (Ch. 11.3, "Try it: the spoofed header") | Spoofed header, IPv6 and trusted-proxy depth covered, no bare asserts; ports in entries (1.2.3.4:5678) are not tested. | Count-from-right and trusted-proxy-list designs both valid; mention the Forwarded header as an alternative. |

## J. Evolving an API and idempotency (Ch. 12–13)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 31 | Stop lost updates with ETags ✅ | applied | code | `GET` returns an `ETag` (hash of the version); `PUT` without `If-Match` → 428, with a stale one → 412, with the current one → 200 and a new ETag (Ch. 12.6) | Lost-update flow is well tested; 7 bare asserts on status codes; weak ETags (W/) are not exercised. | Any version counter or content hash works as ETag; optional: If-None-Match on GET (304). |
| 32 | A payment endpoint that is safe to call twice ✅ | challenge | code | Outcome 2. `POST /payments` with `Idempotency-Key` (Ch. 13.3–13.6): the first call charges a fake provider once and stores the response; a repeat with the same key and body returns the **same** response and does not charge again; same key + different body → 422; a request still in progress → 409; keys are scoped per user; the test calls 2, 3 and 10 times and counts provider charges | Thorough, includes threads for in-progress conflict; 13 of 64 asserts bare, mostly provider.charges comparisons. | Storage and key-scoping design are free; stretch: key expiry and recovery after a crash mid-charge. |
| 33 | Why "check, then insert" is not enough ✅ | deep | explain | `assessment = "explain"`. Explain why a client cannot tell "failed" from "succeeded but the reply was lost", why idempotency keys solve it, why a read-then-write check races, and why the key must be stored in the same transaction as the effect (Ch. 13.1–13.4, "Try it: what is wrong with this design?") | Good model answer (about 550 words); no rubric listing race window, unique constraint and conflict response. | Unique-constraint or insert-first designs both valid; optional: a timeline diagram. |

## K. Input handling (Ch. 14)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 34 | Path traversal and SSRF guards ✅ | deep | code | `safe_join(base, user_path)` (resolved path must stay inside `base`; `..`, absolute paths, symlinks in `tmp_path`) and `check_url(url, resolve)` (http/https only, resolve **first**, then reject loopback/private/link-local/metadata IPs, Ch. 14.6, "Try it: why resolve before checking?") | Resolver injected; IPv6, decimal and hex IP forms, symlinks covered; only 2 bare asserts. | Path guard via resolve or commonpath, SSRF via allow or block list; all pass. |

## L. Project (Ch. 17)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 35 | Audit and harden an API ✅ | challenge | code | `assessment = "build"`. Given `build_app(insecure=True)` (the chapter's style of Ch. 17.1, shortened): the learner writes `build_hardened_app()`. The tests are the audit findings, red on the insecure app and green on the hardened one: login does not reveal accounts and is throttled, passwords hashed, tokens expire, no IDOR on orders, payments idempotent, redirects only to allowed hosts, no secrets in logs, one error format with no tracebacks | Large project suite; 7 bare asserts and a fixture seeding a clock from time.time() (check it cannot flake); statement should map f1-f6 to named findings. | Tests check behaviour so any fix passes; second level: write the audit report before fixing. |

## Module summary

- Many problems have bare asserts (21 of 35 files); worst: p032 (13), p026, p028, p031, p035 (7 each), p009, p023, p027 (6). Add messages naming the likely mistake first.
- Trace/explain rows (p001, p002, p008, p013, p017, p022, p025, p029, p033) are all-or-nothing exact match or self-rated; p022 and p025 need fastapi and were not re-run.
- p001: arguable STRIDE scenarios and placeholder numbers in the answer format; fix the statement before the tests.
- Hint ladders and solutions are present everywhere; strong tests: p003, p011, p015, p034. Weakest coverage: p021 (5 asserts).

## Counts check

Tiers: drill 1, 2, 3, 5, 8, 10, 11, 15, 17, 22, 25, 27 (12); applied 4, 6, 7, 9, 12, 16, 18, 19, 20, 21, 23, 28, 31 (13); deep 13, 14, 26, 29, 30, 33, 34 (7); challenge 24, 32, 35 (3). Total 35.
Kinds: trace 1, 13, 17, 22, 25, 29 (6); explain 2, 8, 33 (3); code 26.

## Risks and open questions

- p035 is large: keep the insecure app to ~120 lines and 8 findings; the full 10-finding audit of Ch. 17 stays in the chapter.
- p032's "in progress → 409" needs two overlapping requests; test it by calling the handler function directly with a provider that blocks on a `threading.Event`, not with real concurrency in `TestClient`.
- Security wording ages (password guidance, OWASP list order). `answer.md` files cite the chapter's sections, not outside documents, so they stay consistent with the course.
