# Problem plan: swe.09 Deployment, observability and operations (30 problems)

Rules: [README.md](README.md) (shared rules R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style. Ids `swe.09.p001`…`p030`.

**Mix:** 10 drill, 12 applied, 6 deep, 2 challenge. **Kinds:** 22 code, 5 trace, 3 explain.
**assessment:** explain = p029, trace = p026, fix = p027, build = p030.
**★ core set:** p003, p006, p013, p014, p015, p017, p019, p025, p026, p027, p028, p029, p030 (outcomes: trace one failing request through logs by its request ID; roll back a bad deployment).

**Testing notes**
- **Docker, Compose, Nginx, Gunicorn, Prometheus, systemd and GitHub Actions are never run by a test** (swe offline rule). Problems work on **their text** (a Dockerfile, a compose YAML read with `pyyaml`, a workflow YAML, an Nginx access-log line, Prometheus exposition text) or on a **Python model of their behaviour** (layer cache, leaky bucket, health checks, a deploy pointer). The chapter's tutorials with captured output remain the place to see the real tools.
- The service problems reuse the chapter's FastAPI service shape (Ch. 5.1: `Settings`, `ConfigError`, `JsonFormatter`, `RequestContext`, `Metrics`, `create_app(settings)`), tested with `TestClient` and `caplog`; the request id lives in a `contextvars.ContextVar`.
- **Deploys use a pointer file, not a symlink:** `releases/<version>/` folders and `current` written with `os.replace` (atomic on every OS). Symlinks need extra privileges on Windows, so no test creates one.
- Signals: no test sends real signals; graceful shutdown is driven by calling the handler function.
- Time is injected everywhere (backup rotation, SLO windows).

## A. Processes and configuration (Ch. 1–3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | How many workers? ✅ | drill | code | `worker_plan(cpus, app_kind, memory_mb, mb_per_worker)` → Gunicorn sync workers `2*cpus+1` capped by memory; Uvicorn workers = cpus for async; (Ch. 2.4, "Try it: how many workers?") | Pure formula with 7 tests; one bare assert on a dict result; the 'exactly one worker fits' edge is covered but rounding rules should be stated in the problem text. | Any formula that returns the same plan passes; optional: add a gevent or uvicorn worker class variant. |
| 2 | Signals and graceful shutdown ✅ | drill | explain | what `SIGTERM`, `SIGINT`, `SIGKILL` and `SIGHUP` mean to Gunicorn and to your app, why `SIGKILL` cannot be handled, what "graceful timeout" protects (Ch. 2.6, "Try it: why did the request die?"); checklist | Model answer about 500 words; no rubric for SIGTERM vs SIGKILL, grace period and in-flight requests. | Prose or timeline both work; optional: write the gunicorn settings that fix it. |
| 3 | Settings that fail fast ✅ | drill | code | `Settings.from_env(env: dict)` (Ch. 3.3): required `DATABASE_URL`, `SECRET_KEY` ≥ 32 chars, `PORT` int 1..65535, `LOG_LEVEL` from a set; **all** problems reported in one `ConfigError`; `repr(settings)` hides the secret | Fail-fast settings thoroughly tested with messages, no bare asserts; edge of secret length (32) stated in tests. | Dataclass, pydantic-like class or plain class pass; stretch: nested settings or env prefix. |
| 4 | Who wins? ✅ | drill | trace | `⚠ HAND-TRACE` a default, a `.env` file, a compose `environment:` entry and a shell variable set the same names; write the final value of 5 settings (Ch. 3.2 order) | Output matches running the model (machine-checked, 5 lines). | Exact line match; add one variant with a Compose override. |
| 5 | Read a `.env` file ✅ | drill | code | `parse_dotenv(text)`: comments, blank lines, `export ` prefix, single/double quotes, `=` inside values, no variable expansion; a malformed line raises `ValueError` with the line number | Dotenv rules covered (quotes, export, CRLF, errors name the line); one bare assert on the chapter file. | Any parser that follows the stated rules passes; optional: add variable expansion as a harder level. |

## B. Docker and Compose, as text (Ch. 4–6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 6 | A Dockerfile linter ✅ | applied | code | `lint_dockerfile(text)` → findings: `:latest` or no tag, shell-form `CMD` (no `SIGTERM`, Ch. 5.5), `COPY . .` before installing requirements (cache), no `USER` (runs as root), secrets in `ENV`, `apt-get` without cleanup; the chapter's final Dockerfile (Ch. 5.2) → `[]` | Linter rules broad (unpinned base, shell form, secrets, copy order); 2 bare asserts; message text pinned, so state the exact wording. | Rules can run line by line or on parsed instructions; stretch: add HEALTHCHECK and multi-stage checks. |
| 7 | Which layers rebuild? ✅ | applied | trace | `⚠ HAND-TRACE` a 9-line Dockerfile and three edits (change `app/main.py`, change `requirements.txt`, change the base tag); write the first step that misses the cache each time (Ch. 5.3, "Try it: why is this Dockerfile slow?") | Output matches running the layer model (machine-checked, 5 lines). | Exact line match; ask for the rebuild time saved after reordering COPY. |
| 8 | What does exit code 137 mean? ✅ | drill | code | `explain_exit(code)` → text for 0, 1, 2, 126, 127, 128+n (`SIGKILL` 137 often out of memory, `SIGTERM` 143), using `signal.Signals` names (Ch. "Try it: exit code 137") | Exit-code messages are pinned strings; one bare assert on the unknown-signal message; the exact wording must be in the statement. | Message wording is pinned; optional: accept any text containing the code and the signal name. |
| 9 | Check a compose file ✅ | applied | code | `check_compose(yaml_text)`: the web service `depends_on` the database with `condition: service_healthy`, the database has a `healthcheck`, data in a **named** volume, the database port not published to the host, secrets via `env_file` not inline; the chapter's compose file (Ch. 6.2) → `[]` | Compose linter well tested incl. sorted output; no bare asserts; finding message wording should be shown in the statement. | Any parser (yaml or text) passes; stretch: also check restart policy and resource limits. |

## C. Nginx (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 10 | Read the proxy's access log ✅ | applied | code | `parse_access_line(line)` for the chapter's log format (status, request time, upstream time, request id) and `summarise(lines)`: counts per status, slowest 3 requests, share of 5xx (Ch. "Try it: read the log") | Log summary covers noise lines, 5xx share, slowest three; 3 bare asserts; approx handled for floats. | Any data structure for the summary passes; optional: add percentiles of the request time. |
| 11 | 502 or 504? ✅ | drill | trace | `⚠ HAND-TRACE` 6 backend situations (process down, port wrong, app too slow for `proxy_read_timeout`, app crashes mid-response, healthy, one of two upstreams down); write what the client gets (Ch. 7.4) | Six statuses 200, 502 or 504, with no program; the nginx timeouts must be stated (read vs connect) or answers are ambiguous. | Exact line match; add one situation with proxy_next_upstream retry. |
| 12 | Model `limit_req` ✅ | deep | code | `LimitReq(rate_per_s, burst, nodelay, clock)` as a leaky bucket: `allow(t) -> "pass" | "delayed" | 503`; burst and `nodelay` behave like Ch. 7.5's table; requests at given times | Model of limit_req tested with burst, nodelay and time going backwards; 1 bare assert on pass/delayed list. | Token bucket or leaky bucket both pass; the 'delayed' queue behaviour is pinned. |

## D. Logs and request IDs (Ch. 8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 13 | One JSON object per line ✅ | drill | code | `JsonFormatter` (Ch. 5.1/8.1): `ts`, `level`, `logger`, `msg`, `request_id` from the context var, `extra` fields, exceptions as a single string field; every line `json.loads`; no line breaks inside a record | JSON logging tests thorough (newlines, unicode, exception); 5 bare asserts on single fields. | Formatter or Filter design free; stretch: add contextvars for extra fields. |
| 14 | A request id everywhere ✅ | applied | code | middleware sets the id (reuse a valid `X-Request-ID`, else new), echoes it in the response, logs `request finished` with status and duration, and an unhandled error returns only the id to the client (Ch. 8.2, chapter tests at Ch. 5.1) | Pure ASGI middleware with header echo, ids and error 500; 2 bare asserts on status codes. | Any correct ASGI wrapper passes; optional: honour an X-Request-ID length limit and also trace-parent. |
| 15 | Follow one failing request ✅ | applied | code | Outcome 1. `trace_request(lines, request_id)` over mixed JSON lines from web and worker (some not JSON, some from other requests): the ordered events of that request, the first `ERROR`, and the services it passed through; mirrors the `jq` tutorial (Ch. 8.3–8.4) | Trace logic covers unknown ids and same timestamp; 2 bare asserts on first_error and services. | Any sort-stable implementation passes; optional: follow IDs across services (child ids). |
| 16 | What is wrong with these log lines? ✅ | applied | explain | 6 log lines (a password, a whole request body, an f-string with no fields, a stack trace split over lines, `print`, an error logged at INFO); say what is wrong with each and the fix (Ch. "Try it: what is wrong with these log lines?") | Model answer about 420 words; no per-line rubric (six lines of code). | List or table form works; optional: rewrite the lines correctly. |

## E. Health, shutdown and metrics (Ch. 9–10)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 17 | Liveness and readiness ✅ | applied | code | `/healthz` (process alive, never touches the database) and `/readyz` (database reachable via an injected check, not draining); 503 with the failing check named (Ch. 9.1–9.3, "Try it: which check?") | Liveness vs readiness split tested incl. draining and recovery; 4 bare asserts on JSON payloads. | Any route layout passes; optional: add a startup probe. |
| 18 | Drain before you stop ✅ | deep | code | `Lifecycle`: `on_sigterm()` sets draining (readiness turns 503), in-flight requests are counted, `wait_idle(timeout)` returns when the count hits 0 or the timeout passes; new requests while draining are still served (Ch. 9.5) | Drain and wait_idle tested with thread-safety and timeout; 8 of 21 asserts bare on lifecycle state. | Any threading or counter design passes; stretch: wire a real SIGTERM handler. |
| 19 | Metrics with route templates ✅ | applied | code | the chapter's `Metrics`: a request counter by `method, route, status` (route **template** `/orders/{id}`, never the raw path), a latency histogram; `render()` in Prometheus text format; the test parses the text (Ch. 10.2) | Metrics registry well covered; uses time.perf_counter for duration (fine, observed value not asserted); 7 bare asserts on sample values. | Text layout is pinned; stretch: support labels from query args. |
| 20 | Percentiles from a histogram ✅ | deep | code | `quantile(q, buckets)` from cumulative `le` buckets with linear interpolation (what `histogram_quantile` does); p50/p95/p99 on a skewed example; why the mean hides the tail (Ch. 10.4) | Percentile interpolation matches Prometheus; one bare assert on a tuple of approx values. | Any interpolation consistent with histogram_quantile passes; optional: compare to exact percentile. |
| 21 | Which metric type? ✅ | drill | trace | `⚠ HAND-TRACE` 8 things to measure (requests served, queue length, latency, memory in use, errors, jobs in flight, …); write `counter`, `gauge` or `histogram` (Ch. "Try it: which metric type?") | Eight metric-type scenarios, no program; counter vs gauge for 'queue depth' is arguable. | Exact line match; add a PromQL question per scenario. |
| 22 | Error budgets and burn rate ✅ | deep | code | `budget(slo=0.999, total, failed)` → allowed failures and remaining share; `should_page(windows)` with a fast-burn (1 h) and slow-burn (6 h) rule (Ch. 10.5–10.7) | Budget and burn rate covered, 7 bare asserts on dict values; rounding stated in tests. | Any algebraically equal formula passes; optional: multi-window alert from the chapter. |

## F. CI, deploys and rollback (Ch. 11–12)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 23 | Lint a CI workflow ✅ | applied | code | `check(workflow: dict)` (the chapter's function, Ch. 11.5): actions pinned to a version, `timeout-minutes` on every job, `permissions` set, the cache key hashes the lock file, the test job runs the same command as `make test`; returns `(severity, message)` pairs | Workflow linter covers on-key true quirk, permissions and secrets; 6 bare asserts on keyword tuples. | Any YAML parse passes; stretch: add action pinning by SHA. |
| 24 | RPO and RTO from a plan ✅ | drill | code | `worst_case_loss(backup_times, failure_time)` (minutes since the last good backup) and `restore_time(size_gb, mb_per_s, fixed_minutes)`; compare with targets (Ch. "Try it: RPO and RTO") | RPO and RTO formulas with worst-gap logic well tested; one bare assert on dict result. | Any formulation passes; optional: add cost of backups as a trade-off. |
| 25 | Deploy with automatic rollback ✅ | challenge | code | Outcome 2. `deploy(root, version, files, health_check)`: write `releases/<version>/`, switch the `current` pointer atomically, run the health check (injected), on failure **switch back** and keep the failed release for inspection; keep the last 5 releases; a second failure in a row still leaves the last good version live (Ch. 12.3) | Release directory with pointer, rollback and pruning tested; 8 of 35 bare asserts on file text. | Symlink or pointer-file both pass; stretch: add health-check retries. |
| 26 | Why did the rollback work? ✅ | deep | trace | `assessment = "trace"`. `⚠ HAND-TRACE` a timeline of 5 deploys, one with an additive migration and one with a destructive one; write which version is live after each step and whether "roll back" is still safe or "roll forward" is needed (Ch. 12.4, "Try it: roll forward or back?") | Output matches running the rollback model (machine-checked, 6 lines). | Exact line match; add a second case with a failing migration. |
| 27 | Fix the deploy that leaves a broken release live ✅ | applied | code | `assessment = "fix"`. The given script switches `current` before the health check, does not restore on failure, and deletes the previous release first; tests: a failing health check leaves the old version live and untouched, and the pointer never names a half-written folder | Fix-style deploy bug; 10 of 22 asserts bare, so the fix test does not say which broken invariant it breaks; add messages. | Any fix preserving the old release passes; hint ladder could first point to the failing test. |

## G. Backups and operations (Ch. 13–14)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 28 | Backups with rotation and a drill ✅ | applied | code | `backup(db_file, backup_dir, keep=7, now)` with `sqlite3.Connection.backup`, timestamped names, oldest beyond `keep` removed; `drill(backup_file, min_orders)` restores into a temp file and checks integrity and a minimum row count (Ch. 13.2) | Backup rotation and drill tested; 8 bare asserts on paths and counts; WAL case covered. | Sqlite3 backup API or VACUUM INTO both fine; stretch: encrypt the backup. |
| 29 | Roll back or forward, and the first five minutes ✅ | deep | explain | `assessment = "explain"`. For an alert "5xx at 30% after deploy 1.4.2": the first five minutes (stabilise, communicate, find the request ids), the decision rule for rolling back, what goes into the postmortem (Ch. 12, 14.1–14.2, "Try it: first five minutes") | Model answer about 670 words (longest); no rubric for the five-minute checklist. | Bullets or runbook format; optional: write the runbook for their own app. |

## H. Project (Ch. 15)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 30 | Operate the API ✅ | challenge | code | `assessment = "build"`. `create_app(settings)` with fail-fast settings, JSON logs with request ids, `/healthz` and `/readyz`, `/metrics` with route templates, graceful draining; plus `DOCKERFILE`, `COMPOSE` and `WORKFLOW` text constants that must pass the p006, p009 and p023 checkers (bundled in the test). Tests: a failing request is traceable by id end to end, readiness flips during drain, metrics count the 500, the deployment texts are clean | Project test 54 asserts with 15 bare; good coverage of probes, ids, drain; messages should name which phase failed. | Behaviour-only tests so any layout passes; second level: add metrics and CI. |

## Module summary

- Bare asserts in 20 of 30 problems; worst: p030 (15 of 54), p027 (10), p018, p025, p028 (8), p019, p022 (7).
- p027 is a fix problem with 10 bare asserts: add messages naming the broken invariant.
- Trace rows p004, p007, p026 verified by running; p011, p021 have no program, so no machine check.
- p019 and p030 depend on time/perf counters in test helpers; keep real durations out of asserts.

## Counts check

Tiers: drill 1, 2, 3, 4, 5, 8, 11, 13, 21, 24 (10); applied 6, 7, 9, 10, 14, 15, 16, 17, 19, 23, 27, 28 (12); deep 12, 18, 20, 22, 26, 29 (6); challenge 25, 30 (2). Total 30.
Kinds: trace 4, 7, 11, 21, 26 (5); explain 2, 16, 29 (3); code 22.

## Risks and open questions

- The Dockerfile/compose/workflow checkers are **teaching subsets**; `problem.md` lists their exact rules so a learner's correct-but-different file is not punished for a rule that is not listed.
- p007 and p011 describe Docker and Nginx behaviour: base the expected answers on the chapter's captured tutorial output, not on memory.
- p020's interpolation must match the chapter's description of `histogram_quantile`; if the chapter does not define it precisely, state the formula in `problem.md`.
