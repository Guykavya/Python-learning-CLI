# Problem plan: swe.05 FastAPI (50 problems)

Rules: [README.md](README.md) (shared rules R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style. Ids `swe.05.p001`…`p050`.

**Mix:** 18 drill, 19 applied, 9 deep, 4 challenge. **Kinds:** 37 code, 9 trace, 4 explain.
**assessment:** explain = p016, trace = p015, fix = p017, build = p050.
**★ core set:** p003, p004, p006, p011, p015, p016, p017, p018, p020, p022, p024, p025, p029, p031, p033, p034, p035, p040, p047, p050 (outcomes: a validated, documented, tested API from an empty folder; where validation happens and what a 422 means).

**Testing notes**
- `solution.py` defines `app` (or `create_app(settings)` from p021 on). Tests use `with TestClient(app) as client:` (the `with` runs the lifespan). `httpx2` is installed so Starlette shows no deprecation warning.
- Replace dependencies with `app.dependency_overrides[get_db] = ...` (Ch. 9.6) and clear them in a fixture `finally`.
- **SQLite and threads:** TestClient runs sync endpoints in a thread pool, so an in-memory database needs `create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)`; otherwise use a file in `tmp_path`. Async problems use `sqlite+aiosqlite:///` on a `tmp_path` file.
- Async timing problems (p027, p028) run `httpx.AsyncClient(transport=httpx.ASGITransport(app=app))` with `asyncio.gather` inside `asyncio.run`; sleeps of 0.3 s, thresholds with wide margins (concurrent < 0.6 s, serial ≥ 0.85 s).
- 422 problems compare `detail[i]["loc"]` and `detail[i]["type"]` only (Pydantic v2 error types like `missing`, `int_parsing`, `greater_than_equal` are stable); never the human `msg` text.
- Unhandled errors: `TestClient(app, raise_server_exceptions=False)` to see the 500 the user would get.
- WebSockets: `client.websocket_connect("/ws/...")`. JWT: `pyjwt` with a fixed key and an injected clock for expiry.
- Import cost: FastAPI + TestClient ~0.6 s; SQLModel/SQLAlchemy add ~0.5 s.

## A. ASGI (Ch. 1–2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | A hand-written ASGI app ✅ | drill | code | `async def app(scope, receive, send)` (Ch. 1.2): `/hello` → 200 JSON, else 404; the test drives it in-process with fake `receive`/`send` and checks the `http.response.start` and `http.response.body` messages | Tier looks high for a drill (15 asserts, 6 tests); consider applied. | Tests check behaviour not structure, so loops, comprehensions or helpers all pass; add a starter variant with a skeleton for beginners and none for experts. |
| 2 | ASGI versus WSGI ✅ | drill | explain | why one WSGI worker handles one request at a time, what an event loop adds, why WebSockets need ASGI; checklist from Ch. 1.1 | Add a short rubric (full / partial / missing for each numbered question) and a note on length so a vague answer is not rated as correct. | Allow a bullet-list answer and give one extra stretch question; the model answer should say that other valid examples are fine. |

## B. Parameters (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 3 | Where does each parameter come from? ✅ | drill | trace | `⚠ HAND-TRACE` the chapter's `user_posts(user_id: int, limit: int = 10, draft: bool = False, tag: str | None = None)`; 8 URLs (`draft=yes`, `draft=0`, `limit=abc`, missing id…); write the status and the returned dict or the 422 `loc` | Check that problem.md shows the exact answer format for the 8-line expected.txt (case, spacing, numbering) so a right idea is not marked wrong by layout. | Make sure the checker ignores whitespace and case, and optionally let the learner ask for the hint of only the line they are unsure about. |
| 4 | Constrain the parameters ✅ | drill | code | `Annotated[int, Path(ge=1)]`, `Query(max_length=30, pattern=...)`, a list query `?tag=a&tag=b`; the test checks good calls and that each bad one is a 422 at the right `loc` | One bare assert in good values lacks a message; otherwise the checks cover the statement well. | Many exact status/body asserts (6 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |
| 5 | Headers and cookies ✅ | drill | code | `user_agent: Annotated[str | None, Header()]` (underscore → hyphen), `X-Request-ID` header, a `session` cookie; missing optional ones give `None` | One bare assert in everything sent lacks a message; otherwise the checks cover the statement well. | Tests check behaviour not structure, so loops, comprehensions or helpers all pass; add a starter variant with a skeleton for beginners and none for experts. |

## C. Bodies and Pydantic v2 (Ch. 4–5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 6 | A task body ✅ | drill | code | `TaskIn(title: str, priority: int = 3, tags: list[str] = [])`; `POST /tasks` returns 201 with an id; body sent as form data or as a list → 422 | 2 bare asserts (in list returns stored tasks) still lack a mistake-naming message; the rest are fine. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 7 | Several body parts ✅ | applied | trace | `⚠ HAND-TRACE` endpoints with one model, two models, a model + `Body(embed=True)`, a model + a single `Body()` int (Ch. 4.2); write the JSON shape each expects | Answer is an exact-match 9-line file: add a per-line explanation to solution.md so a wrong line shows which rule was misread. | Offer a second variant of the snippet with one change (optional harder round) so the learner re-predicts after reading the solution. |
| 8 | Field constraints and aliases ✅ | drill | code | `Field(min_length=, gt=, alias="userName")`, `populate_by_name`; checks both names and the 422 for each constraint | 2 bare asserts (in python name is accepted too, model in python accepts both names) still lack a mistake-naming message; the rest are fine. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 9 | Lax or strict? ✅ | drill | trace | `⚠ HAND-TRACE` `Lax(n: int, ok: bool)` and `Strict` with `strict=True` (Ch. 5.4); for inputs `"5"`, `5.0`, `5.5`, `"true"`, `"yes"`, `1`, write the stored value or `error` | Check that problem.md shows the exact answer format for the 7-line expected.txt (case, spacing, numbering) so a right idea is not marked wrong by layout. | Make sure the checker ignores whitespace and case, and optionally let the learner ask for the hint of only the line they are unsure about. |
| 10 | Field validators ✅ | applied | code | `@field_validator`: strip and lower-case the email, reject disposable domains from a list, title-case the name; `mode="before"` for a comma string → list | One bare assert in interests default is empty lacks a message; otherwise the checks cover the statement well. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 11 | Rules across fields ✅ | applied | code | `Booking(start, end, guests, room)` with `@model_validator(mode="after")`: end after start, max 4 guests for `"double"`; the 422 `loc` is the model root (`["body"]`) | 2 bare asserts (in good bookings) still lack a mistake-naming message; the rest are fine. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 12 | Discriminated unions ✅ | deep | code | `Payment = Annotated[Card | Bank | Upi, Field(discriminator="method")]`; each method's fields validated; an unknown method gives one clear error, not three (Ch. 5.9) | Solid: statement, tests and hints line up; only polish is a message on the most likely wrong answer. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 13 | Computed fields and output names ✅ | applied | code | `@computed_field` `total_paise`, `serialization_alias="createdAt"`, `model_dump(by_alias=True, exclude_none=True)` | None needed beyond a failing-output check: assert messages already name the mistakes. | Tests check behaviour not structure, so loops, comprehensions or helpers all pass; add a starter variant with a skeleton for beginners and none for experts. |
| 14 | Models from ORM objects ✅ | drill | code | `model_config = ConfigDict(from_attributes=True)`; `UserOut.model_validate(fake_orm_user)`; extra attributes (the hash) are not copied | 2 bare asserts (in nested object becomes a nested model, endpoint user without team) still lack a mistake-naming message; the rest are fine. | Add a second hint path (question only vs pseudocode) and an optional stretch requirement so learners can stop at the core or push on. |

## D. Where validation happens: the 422 (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 15 | Read a 422 ✅ | deep | trace | `assessment = "trace"`. `⚠ HAND-TRACE` 5 bad requests to the chapter's `POST /projects/{project_id}/tasks` (Ch. 6.2): bad path id, missing body field, wrong type in a nested list, bad query, invalid JSON; write each `detail` item as `loc` + `type`, in order | Check that problem.md shows the exact answer format for the 7-line expected.txt (case, spacing, numbering) so a right idea is not marked wrong by layout. | Make sure the checker ignores whitespace and case, and optionally let the learner ask for the hint of only the line they are unsure about. |
| 16 | Where does validation happen? ✅ | applied | explain | `assessment = "explain"`. Outcome 2. Type hints describe, Pydantic enforces at the edge; what a 422 means and what it is **not** (not a server bug, not a business rule failure like "title taken" = 409); request lifecycle (Ch. 6.1, 6.3) | No automatic check exists, so list the must-mention points (with one wrong-but-tempting claim) next to the model answer to make self-rating reliable. | Add an optional second prompt (argue the opposite side or a different framework) so strong learners extend the answer, weaker ones just do the core points. |

## E. Responses (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 17 | Fix the leaky response ✅ | applied | code | `assessment = "fix"`. Registering returns the stored user **with its password hash**; fix with `response_model=UserOut` (Ch. 7.2, "Try it: the leaky response"); tests check no `password`/`hash` key at any depth and the 201 status | Tests are thorough; add a test for the second most likely wrong approach (see mistakes.md) so it fails loudly. | Tests check behaviour not structure, so loops, comprehensions or helpers all pass; add a starter variant with a skeleton for beginners and none for experts. |
| 18 | `PATCH` only what was sent ✅ | applied | code | `TaskPatch` with all-optional fields; `model_dump(exclude_unset=True)`; sending `{"due": null}` clears the date but omitting `due` keeps it | One bare assert in omitting due keeps the date lacks a message; otherwise the checks cover the statement well. | Add a second hint path (question only vs pseudocode) and an optional stretch requirement so learners can stop at the core or push on. |
| 19 | Status codes and `Location` ✅ | drill | code | create → 201 with `Location`, delete → 204 with an empty body, conflict → 409 via `HTTPException` | One bare assert in delete missing is 404 lacks a message; otherwise the checks cover the statement well. Tier looks high for a drill (18 asserts, 9 tests); consider applied. | Many exact status/body asserts (7 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |

## F. Errors (Ch. 8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 20 | One error shape for the whole API ✅ | applied | code | handlers for `HTTPException`, `RequestValidationError` and a domain `NotFound` that all return `{"error": {"code", "message", "details"}}` (Ch. 8.2); 422 details keep `loc` | 5 bare asserts (in unknown route is enveloped, http exception headers are kept) still lack a mistake-naming message; the rest are fine. | Many exact status/body asserts (9 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |
| 21 | A 500 that tells nothing ✅ | deep | code | a catch-all handler logs the traceback with a request id and returns a generic 500 envelope containing only that id; tested with `raise_server_exceptions=False` and `caplog` | 2 bare asserts (in success is untouched) still lack a mistake-naming message; the rest are fine. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |

## G. Dependency injection (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 22 | A pagination dependency ✅ | drill | code | `Pagination = Annotated[Page, Depends(page_params)]` reused by 3 endpoints; `limit` 1..100, `offset ≥ 0`; one source of truth | None needed beyond a failing-output check: assert messages already name the mistakes. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 23 | Count the calls ✅ | applied | trace | `⚠ HAND-TRACE` a dependency tree where `get_db` is used by two sub-dependencies and the endpoint (Ch. 9.3, "Try it: count the calls"); write how many times each runs per request, then with `use_cache=False` | Make sure at least one line is a trap that mistakes.md names (the common wrong guess), so a lucky pass is unlikely. | Compare line by line and report which lines differ rather than only pass/fail, so partial understanding still gets feedback. |
| 24 | Setup and cleanup with `yield` ✅ | applied | code | `get_session()` yields a session, commits on success, rolls back on an exception, always closes; the test's fake session records the calls for a good and a failing request | Solid: statement, tests and hints line up; only polish is a message on the most likely wrong answer. | Optional harder variant: add one more rule or input shape (e.g. get session is a generator) as a stretch; tests check behaviour, so any structure passes. |
| 25 | Make it testable with overrides ✅ | applied | code | refactor an endpoint that reads the clock and settings directly into `Depends(get_clock)`, `Depends(get_settings)`; tests override both and check "overdue" logic | None needed beyond a failing-output check: assert messages already name the mistakes. | Tests monkeypatch internals; allow equivalent designs (injected clock or patched function) and optionally add a version with a real dependency. |
| 26 | A class dependency with state ✅ | deep | code | `RateLimit(limit, window)` instance used as `Depends(RateLimit(3, 60))`, keyed by API key, fake clock override; 4th call → 429 with `Retry-After` | 2 bare asserts (in keys are counted separately, each endpoint has its own limiter) still lack a mistake-naming message; the rest are fine. | Concurrency check: accept either locking or retry/version-check strategies, and run the race several times so it cannot pass by luck. |

## H. Async and async databases (Ch. 10–11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 27 | Who blocks the event loop? ✅ | deep | trace | `⚠ HAND-TRACE` three endpoints: `async def` with `time.sleep(0.3)`, `def` with `time.sleep(0.3)`, `async def` with `await asyncio.sleep(0.3)`; three concurrent calls to each; write which finish together and which one at a time (Ch. 10.2), not the exact times | Check that problem.md shows the exact answer format for the 4-line expected.txt (case, spacing, numbering) so a right idea is not marked wrong by layout. | Make sure the checker ignores whitespace and case, and optionally let the learner ask for the hint of only the line they are unsure about. |
| 28 | Move blocking work off the loop ✅ | applied | code | an `async def` endpoint must call a blocking `make_report()` via `asyncio.to_thread`; three concurrent requests finish in < 0.6 s; result unchanged | One bare assert in result is unchanged lacks a message; otherwise the checks cover the statement well. | Concurrency check: accept either locking or retry/version-check strategies, and run the race several times so it cannot pass by luck. |
| 29 | An async database with a lifespan ✅ | challenge | code | engine created in `lifespan`, `AsyncSession` dependency, `GET/POST /tasks`; tests run the app twice (fresh database each time) | 6 of 17 asserts have no message (see create list and get, validation); add messages that name the likely mistake, as the authoring rules require. | Tests check behaviour not structure, so loops, comprehensions or helpers all pass; add a starter variant with a skeleton for beginners and none for experts. |
| 30 | The `MissingGreenlet` trap ✅ | deep | code | a response that touches a lazy relationship after the query raises `MissingGreenlet`; fix with `selectinload` in the query (Ch. 11.5); the test checks the JSON includes the tags | Solid: statement, tests and hints line up; only polish is a message on the most likely wrong answer. | Many exact status/body asserts (7 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |
| 31 | One class with SQLModel ✅ | applied | code | `Task(SQLModel, table=True)` plus `TaskCreate`/`TaskRead`; the id is never accepted from the client (Ch. 11.6) | 4 bare asserts (in the client cannot choose the id, list and get) still lack a mistake-naming message; the rest are fine. | Many exact status/body asserts (6 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |

## I. Authentication and authorisation (Ch. 12)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 32 | Password hashing with the standard library ✅ | drill | code | `hash_password` with `hashlib.pbkdf2_hmac`, random salt, iterations stored in the string; `verify` with `hmac.compare_digest`; the same password twice → different strings | One bare assert in verify right and wrong lacks a message; otherwise the checks cover the statement well. Tier looks high for a drill (16 asserts, 8 tests); consider applied. | Tests monkeypatch internals; allow equivalent designs (injected clock or patched function) and optionally add a version with a real dependency. |
| 33 | Tokens with JWT ✅ | applied | code | `make_token(user_id, now)`/`read_token(token, now)` with `pyjwt`: `sub`, `exp`; expired, wrong key, `alg: none` and a tampered payload each raise `InvalidToken` | Solid: statement, tests and hints line up; only polish is a message on the most likely wrong answer. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 34 | `get_current_user` ✅ | applied | code | `OAuth2PasswordBearer(tokenUrl="token")`, `POST /token` with form data, `GET /me`; missing/bad token → 401 with `WWW-Authenticate: Bearer` | 2 bare asserts (in login is a form not json, me with a good token) still lack a mistake-naming message; the rest are fine. | Add a second hint path (question only vs pseudocode) and an optional stretch requirement so learners can stop at the core or push on. |
| 35 | Only your own tasks ✅ | applied | code | two users; reading or editing another user's task returns 404 (do not reveal it exists); listing shows only own tasks (Ch. 12.4) | 2 bare asserts (in owner can edit and delete, login is required) still lack a mistake-naming message; the rest are fine. | Many exact status/body asserts (14 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |

## J. Middleware, CORS, background tasks (Ch. 13–14)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 36 | Request id and timing middleware ✅ | drill | code | `@app.middleware("http")` adds `X-Request-ID` (reuses a valid incoming one) and `Server-Timing`; works for 404s too | One bare assert in unknown paths get the headers too lacks a message; otherwise the checks cover the statement well. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 37 | What will CORS allow? ✅ | deep | trace | `⚠ HAND-TRACE` `CORSMiddleware(allow_origins=[...], allow_credentials=True, allow_methods=["GET","POST"])`; 5 preflight/simple requests from different origins and methods; write status and `Access-Control-Allow-Origin` (or none); confirm by running when writing the answer | Answer is an exact-match 5-line file: add a per-line explanation to solution.md so a wrong line shows which rule was misread. | Offer a second variant of the snippet with one change (optional harder round) so the learner re-predicts after reading the solution. |
| 38 | A background task after the response ✅ | drill | code | `BackgroundTasks.add_task(send_welcome, email)`; the response is returned first; the test's fake outbox has one message after the request; failures in the task do not change the response status | 2 bare asserts (in signup answers 201, one welcome message is sent) still lack a mistake-naming message; the rest are fine. | Tests monkeypatch internals; allow equivalent designs (injected clock or patched function) and optionally add a version with a real dependency. |

## K. WebSockets and uploads (Ch. 15–16)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 39 | A WebSocket echo ✅ | drill | code | `/ws/echo` echoes text upper-cased, `"bye"` closes with code 1000 | One bare assert in the client can leave first lacks a message; otherwise the checks cover the statement well. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 40 | Broadcast to a room ✅ | challenge | code | `ConnectionManager` with rooms (Ch. 15.3): join, broadcast to the room only, remove on `WebSocketDisconnect`; tests open 3 sockets in 2 rooms | 4 bare asserts (in empty rooms are deleted and unknown rooms, three sockets in two rooms) still lack a mistake-naming message; the rest are fine. | Optional harder variant: add one more rule or input shape (e.g. announce from http) as a stretch; tests check behaviour, so any structure passes. |
| 41 | Authenticate a WebSocket ✅ | applied | code | token as a query parameter; bad token → close with code 1008 before accepting messages; messages over 4 KB → close 1009 | 2 bare asserts (in a good token can chat, the limit applies to every message) still lack a mistake-naming message; the rest are fine. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 42 | Safe uploads ✅ | applied | code | `UploadFile`: only `text/csv`, max 1 MB read in chunks (not `.read()` of everything), returns row count; too big → 413 | 5 bare asserts (in wrong type is 415, exactly the limit is allowed) still lack a mistake-naming message; the rest are fine. | Many exact status/body asserts (6 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |

## L. Structure, settings and docs (Ch. 17–19)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 43 | Split into routers ✅ | drill | code | `APIRouter(prefix="/tasks", tags=["tasks"], dependencies=[Depends(require_user)])`; `app.include_router`; the dependency applies to all routes in the router | 3 bare asserts (in the flow with a user) still lack a mistake-naming message; the rest are fine. | Many exact status/body asserts (7 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |
| 44 | Settings from the environment ✅ | drill | code | the chapter's `Settings(BaseModel)` filled from `os.environ` (Ch. 18) (`DATABASE_URL`, `SECRET_KEY` required, `DEBUG` bool); missing secret fails at start-up with a clear error; tests use `monkeypatch.setenv` | One bare assert in strings become typed values lacks a message; otherwise the checks cover the statement well. | Tests monkeypatch internals; allow equivalent designs (injected clock or patched function) and optionally add a version with a real dependency. |
| 45 | Read the OpenAPI schema ✅ | drill | trace | `⚠ HAND-TRACE` given a 3-endpoint app, write the paths, methods, required parameters and response status codes that `app.openapi()` lists (Ch. 19.1); confirm by running when writing the answer | Check that problem.md shows the exact answer format for the 4-line expected.txt (case, spacing, numbering) so a right idea is not marked wrong by layout. | Make sure the checker ignores whitespace and case, and optionally let the learner ask for the hint of only the line they are unsure about. |
| 46 | Flask, FastAPI or Django? ✅ | deep | explain | three project briefs (admin-heavy inventory, real-time task API, a small internal form tool); choose and defend with Ch. 23's table; checklist: async needs, admin, team skills, validation, ecosystem | No automatic check exists, so list the must-mention points (with one wrong-but-tempting claim) next to the model answer to make self-rating reliable. | Add an optional second prompt (argue the opposite side or a different framework) so strong learners extend the answer, weaker ones just do the core points. |

## M. Testing (Ch. 20)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 47 | Validation tests that catch mutants ✅ | challenge | code | the learner writes `CASES = [(payload, expected_status), ...]` for `POST /tasks`; the test runs them against the correct app (all must match) and against 4 mutants (each loosened rule must be caught by at least one case) | Tests are thorough; add a test for the second most likely wrong approach (see mistakes.md) so it fails loudly. | Parametrised cases make it easy to add more inputs; add an optional stretch case set with unusual input shapes. |
| 48 | `async def` or `def`? ✅ | applied | explain | for 5 endpoint bodies (pure computation, `requests.get`, `await client.get`, SQLAlchemy sync session, file read) choose and explain (Ch. 10.3); checklist | Self-rated against answer.md: add a 4-6 item checklist in problem.md that mirrors the numbered questions so the learner can score honestly. | Let the learner answer in words or with a diagram/SQL/code snippet, and add an optional follow-up scenario that applies the same reasoning to a new case. |
| 49 | The life of one request ✅ | deep | trace | `⚠ HAND-TRACE` middleware, dependency with `yield`, endpoint, background task each append to a list; write the order for a successful request and for one where the endpoint raises `HTTPException` | Answer is an exact-match 15-line file: add a per-line explanation to solution.md so a wrong line shows which rule was misread. | Offer a second variant of the snippet with one change (optional harder round) so the learner re-predicts after reading the solution. |

## N. Project (Ch. 22)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 50 | A task-management API ✅ | challenge | code | `assessment = "build"`. `create_app(settings)`: users (register, token), teams (create, add member), tasks per team (CRUD, PATCH, pagination), only team members see a team's tasks, one error envelope, WebSocket `/ws/teams/{id}` that receives `task_created` events. Tests: full flow, outsider gets 404, 422 shapes, WebSocket event after a POST, OpenAPI lists every route | 7 bare asserts (in register and login, missing or bad token is 401 with the) still lack a mistake-naming message; the rest are fine. | Many exact status/body asserts (21 statuses, 0 bodies); accept equivalent JSON key order and whitespace, and test headers case-insensitively. |

## Module summary

- This module is the best on messages (64 bare of 554 asserts). Fix first: p050 (7 bare of 46), p029 (6), p020, p042 (5 each), p031, p040.
- 13 trace/explain problems (p002, p003, p007, p009, p015, p016, p023, p027, p037, p045, p046, p048, p049) need rubrics or per-line explanations.
- p050 (46 asserts) is long; check it is a challenge worth its run time and that failures point at the failing layer.
- Tests with injected clocks and settings are flexible; check that equivalent designs (Depends override vs patch) all pass.
- Depth: AST and file-feature scan of every problem, light manual skim only; cells are heuristic.

## Counts check

Tiers: drill 1, 2, 3, 4, 5, 6, 8, 9, 14, 19, 22, 32, 36, 38, 39, 43, 44, 45 (18); applied 7, 10, 11, 13, 16, 17, 18, 20, 23, 24, 25, 28, 31, 33, 34, 35, 41, 42, 48 (19); deep 12, 15, 21, 26, 27, 30, 37, 46, 49 (9); challenge 29, 40, 47, 50 (4). Total 50.
Kinds: trace 3, 7, 9, 15, 23, 27, 37, 45, 49 (9); explain 2, 16, 46, 48 (4); code 37.

## Risks and open questions

- FastAPI/Pydantic change details between versions (e.g. the 422 `input` field, OpenAPI 3.1 shapes). Traces p015 and p045 are confirmed by running when written; pin the versions used in `solution.md`.
- p027/p028 depend on timing; keep margins wide and the sleeps short. If they prove flaky on Windows, turn p028 into "the order of completion" instead of a time threshold.
- p044 uses the chapter's hand-written `Settings(BaseModel)` read from `os.environ` (Ch. 18); `pydantic-settings` is not installed, so do not use `BaseSettings`.
