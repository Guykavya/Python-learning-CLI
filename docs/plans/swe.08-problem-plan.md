# Problem plan: swe.08 Caching, queues and background work (30 problems)

Rules: [README.md](README.md) (shared rules R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style. Ids `swe.08.p001`…`p030`.

**Mix:** 10 drill, 12 applied, 6 deep, 2 challenge. **Kinds:** 21 code, 6 trace, 3 explain.
**assessment:** explain = p017, trace = p023, fix = p007, build = p030.
**★ core set:** p002, p004, p006, p007, p012, p017, p018, p019, p022, p023, p027, p030 (outcome: a worker that gives the same result when a task runs twice).

**Testing notes**
- **No Redis server, no `redis`/`fakeredis` package.** The chapter's `MiniRedis` (Ch. 3.2: strings, `SET NX EX`, `INCR`, `EXPIRE`, `TTL`, hashes, sorted sets, with an injected clock) goes into `conftest.py` for every problem except p004, where the learner writes the subset. `problem.md` shows its interface; the real Redis commands are named so the knowledge transfers.
- **Queues run on SQLite** files in `tmp_path` (the chapter's `JobQueue`, Ch. 9). Workers are driven step by step (`worker.run_once()`), not as background threads, except p012/p019 which use 2–20 threads with joins and timeouts.
- **Crashes are simulated** with the chapter's `Crash(BaseException)` and `CrashAt(point)` (Ch. 11.4) and a `FakeMailProvider` that records sends and can time out after sending; never `os.kill`. The chapter's `kill -9` demo (Ch. 16.4) stays a "Try it on your machine".
- Time is a fake clock everywhere (TTL, leases, backoff, cron).
- **Celery** (p026) is installed and imports in 0.3 s, but in eager mode (`task_always_eager`) `autoretry_for` raises `celery.exceptions.Retry` instead of retrying (measured 2026-11-18), so tests check the task's **options** (`acks_late`, `max_retries`, `autoretry_for`, `retry_backoff`) and the eager success path only, never real retries or a broker.

## A. Caching basics (Ch. 1–3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Cache or queue? ✅ | drill | trace | `⚠ HAND-TRACE` 8 situations (slow product page, sending 10,000 e-mails, a report that takes 2 minutes, a rate limit, …); write `cache`, `queue`, `both` or `neither` (Ch. "Try it: cache or queue?") | Eight cache-or-queue scenarios, no program; two scenarios can be defended both ways unless the statement fixes the assumption. | Exact line match; allow a one-line reason, or accept both when the scenario needs both tools. |
| 2 | A TTL + LRU cache ✅ | drill | code | `TTLCache(maxsize, ttl, clock)` (Ch. 2.5): `get` returns `None` after expiry, `set` evicts the least recently **used**, a `get` refreshes recency; hits/misses counted | TTL boundary, LRU order, falsy values and hit ratio covered; 5 bare asserts on cache.get; no thread-safety test although caches are shared. | Dict plus OrderedDict or linked list all pass; stretch: size in bytes or per-entry cost instead of count. |
| 3 | Is the cache paying off? ✅ | drill | code | `hit_ratio(events)` and `mean_latency(ratio, hit_ms, miss_ms)`; `break_even_ratio(...)` when a cache lookup itself costs time (Ch. 2.1, "Try it: size the cache") | Hit ratio, latency and break-even tested with messages, no bare asserts; the break-even formula needs one stated edge (ratio exactly equal). | Closed form or search loop pass; optional: add a third cost tier (stale hit). |
| 4 | MiniRedis, the core commands ✅ | applied | code | `SET` with `ex=` and `nx=`, `GET`, `DEL`, `INCR` (error on non-integers), `EXPIRE`, `TTL` (−2 missing, −1 no expiry) with a fake clock; lazy expiry on read | Wide MiniRedis command coverage incl. atomic incr across threads; 8 bare asserts on get. | Any internal storage passes; stretch: add more commands (MGET, LPUSH) or SET with XX. |
| 5 | Why is `INCR` safe? ✅ | drill | explain | single-threaded command execution, read-modify-write in one command vs `GET` then `SET` from two clients (Ch. "Try it: why is INCR safe?"); checklist | Model answer about 400 words; no rubric for the read-modify-write race and why INCR is atomic. | Prose or timeline both fine; optional: show INCR vs GET+SET in a two-thread demo. |

## B. Cache-aside, keys and invalidation (Ch. 4–5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 6 | A catalogue behind a cache ✅ | applied | code | `Catalog(db, cache, ttl=300)`: cache-aside `get_product`; a missing product is cached as "not found" for 30 s (Ch. "Try it: why the 404 is cached"); the fake database counts reads | Cache-aside, 404 caching and invalidation order covered; 3 bare asserts on db.reads counts. | Key and JSON format pinned by tests; stretch: negative-cache TTL and write-through variant. |
| 7 | Fix the shared cache key ✅ | applied | code | `assessment = "fix"`. Prices depend on the customer's tier but are cached under `product:{id}`, so Ravi sees Asha's member price (Ch. 4.4). Fix the key; tests alternate users and check each sees their own price and that public data is still shared | Fix-style, 6 tests; one bare assert on product_info; add a test that cached key never contains user data for unknown tiers. | Any key scheme including tier passes; optional: cache the shared part and apply tier price on read. |
| 8 | Good cache keys ✅ | drill | code | `cache_key(namespace, version, **params)`: sorted params, `None` dropped, long keys hashed with SHA-256, no spaces; the same params in any order give the same key | Order, None, zero, version and long-parameter hashing covered; no bare asserts. | Several valid key formats; tests pin one (hashed long params) which the statement should say. |
| 9 | Delete-after-write is not enough ✅ | deep | trace | `⚠ HAND-TRACE` the chapter's interleaving runner (Ch. 5.2): for the 6 interleavings of a reader (read DB, store) and a writer (update DB, delete cache), write the final cache value; mark the stale ones | The program needs the chapter's miniredis module, so I could not re-run it; the 7 expected lines are unverified by me. | Exact line match; add a variant with the fix applied and ask for the new interleaving. |
| 10 | Invalidate with a generation number ✅ | applied | code | keys `product:{id}:g{gen}`; a write bumps `gen` with `INCR`; old entries are never read again and expire by TTL (Ch. 5.3); the race of p009 no longer leaves a stale value (the test replays the interleavings) | Generation key idea tested with an interleaving scenario; 3 bare asserts incl. the OLD value check; error message should say stale value was served. | Key formats pinned; a version in the row instead of Redis is an alternative worth mentioning. |

## C. Stampedes and other Redis jobs (Ch. 6–7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 11 | Count the loads ✅ | drill | trace | `⚠ HAND-TRACE` 20 requests miss at once; write how many times the loader runs with `get_naive` and with `get_single_flight` (Ch. "Try it: count the loads"); confirm by running when writing | Output matches running the program (machine-checked, 6 lines). | Exact line match; add a question changing the arrival rate to predict the new load count. |
| 12 | Single flight with a lock ✅ | deep | code | `get_single_flight(cache, key, loader, ttl, lock_ttl)` using `SET NX EX` as a lock; 20 threads → loader runs once, all get the value; a loader that raises releases the lock | Uses real threads and time.sleep(0.1); timing can flake on a slow machine; 3 bare asserts. | Lock timeout and poll interval free; any NX-lock design passes; stretch: wait with backoff. |
| 13 | Stale-while-revalidate and TTL jitter ✅ | deep | code | `get_swr(key, soft, hard)`: fresh → cached; soft-expired → serve stale and refresh once; hard-expired → load; TTLs get ±10% jitter from an injected `rng` (Ch. 6.2) | SWR, jitter and lock use tested; one bare assert; jitter is random so the test needs a seeded rng or range-only check. | Jitter range is a pinned choice; optional: a different refresh policy (probabilistic early expiry). |
| 14 | `BackgroundTasks` is not a queue ✅ | drill | explain | what is lost on a crash or deploy, what a durable queue adds (persistence, retries, many workers) and what belongs in a job payload (ids, not objects) (Ch. 8.2–8.3); checklist | Model answer about 450 words; no rubric for lost jobs on restart, retries and visibility. | Prose or table both work; optional: sketch the queue replacement. |
| 15 | A shared rate limit that holds ✅ | applied | code | `hit_unsafe` lets 2 workers both pass at the limit; `hit_safe` uses `INCR` + `EXPIRE` on first hit (Ch. 7.2); the test interleaves two "workers" deterministically | Fixed window with INCR and EXPIRE tested; real sleeping helper in conftest (0.05 s); 1 bare assert. | Fixed window is pinned; a sliding-window variant could be a second level. |
| 16 | The lock bug ✅ | deep | code | `release_naive` deletes a lock another worker now holds (Ch. 7.3, "Try it: spot the lock bug"); write `acquire(token)`/`release(token)` that only deletes its own lock (compare token, then delete, in one MiniRedis call `delete_if_equals`) | Atomic release by Lua-like compare-and-delete tested; 2 bare asserts on lock keys. | Any atomic compare-and-delete passes; stretch: renewable lock with heartbeat. |

## D. Queues, workers and delivery (Ch. 8–10)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 17 | Pick the delivery guarantee ✅ | applied | explain | `assessment = "explain"`. At-most-once, at-least-once, "exactly-once effect"; ack before or after work and what each loses or duplicates; why duplicates are normal (Ch. 8.4, 11.1, "Try it: pick the guarantee") | Model answer about 520 words; no rubric for at-most, at-least and exactly-once with the crash window. | Table or prose; optional: apply to the learner's own job. |
| 18 | A durable job queue on SQLite ✅ | applied | code | `JobQueue(path, clock)`: `enqueue(kind, payload, run_at=None, dedupe_key=None)`, `claim(worker)` (oldest due job, lease 30 s, one transaction), `ack`, `fail`; delayed jobs wait; a dedupe key enqueued twice gives one job (Ch. 9.2–9.4) | Durable queue suite is broad (restart, lease, dedupe, retry, dead); 9 of 37 asserts bare on state and attempts. | Schema free; any SQL claim strategy passes; stretch: priority queues or batch reserve. |
| 19 | Leases and the worker name ✅ | deep | code | a worker that crashed leaves a leased job; after the lease the job is claimable again; the old worker's late `ack` is rejected because the name no longer matches (Ch. 9.5, "Try it: why check the worker name?"); 4 threads claiming 200 jobs → no job claimed twice | Three SQL statements tested with multiple workers; 3 bare asserts; thread-based claims can flake. | Single UPDATE or transaction both pass; optional: heartbeat extension. |
| 20 | What happens to the job? ✅ | applied | trace | `⚠ HAND-TRACE` 6 handler outcomes (success, `RetryLater`, `PermanentError`, `KeyError`, timeout, success on attempt 5 of 5); write status, attempts and `run_at` offset (Ch. 10.1, "Try it: classify the error") | Needs the chapter's jobqueue module, so I could not re-run it; the expected lines are unverified by me. | Exact line match; add the retry-delay values as an extension. |
| 21 | Backoff, dead letters and redrive ✅ | applied | code | `backoff_delay(attempt, base, cap, rng)` (Ch. 12.1); after `max_attempts` the job goes to `dead` with the last error; `redrive(job_id)` resets attempts; redriving a job whose effect already happened is safe only with p022's rule | Backoff, dead letter and redrive tested; 7 bare asserts on state and result strings. | Backoff formula pinned; accept jitter via injected rng; stretch: per-error-class policy. |

## E. Idempotent workers (Ch. 11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 22 | An e-mail worker that survives crashes ✅ | challenge | code | Outcome. `make_safe_handler(db_path, provider)` (Ch. 11.5): records intent in an e-mail log with a unique key, passes the key to the provider, marks sent afterwards. The test runs the job with **every** crash point (`before_send`, `after_send_before_mark`, `after_mark_before_ack`) and with duplicate deliveries: each customer gets exactly one e-mail | Crash at every point and lost responses are tested; 4 bare asserts on states list. | Any idempotency design passes; stretch: provider that is not idempotent. |
| 23 | Which crash window? ✅ | deep | trace | `assessment = "trace"`. `⚠ HAND-TRACE` the **naive** handler (Ch. 11.4) with a crash at each of 4 points and one retry; write how many e-mails each customer receives (Ch. "Try it: which window?") | Output matches running the model (machine-checked, 7 lines). | Exact line match; ask which window each fix covers. |
| 24 | The outbox ✅ | applied | code | `place_order(conn, order)` writes the order **and** an outbox row in one transaction; `relay(conn, queue)` moves unsent outbox rows to the queue and marks them; a crash between relay steps sends at most one duplicate, which the dedupe key absorbs (Ch. 11.7) | Outbox atomicity and relay crash tested; 5 bare asserts on counts. | Table layout free; stretch: ordered delivery per aggregate. |
| 25 | A deterministic, atomic report ✅ | drill | code | `build_report(rows, month)` returns the same bytes for the same input (sorted rows, no timestamps); `write_atomic(path, data)` via a temp file and `os.replace`; a crash mid-write leaves the old file intact (Ch. 11.8) | Deterministic and atomic write tests, crash points; one bare assert on file bytes. | Temp file plus rename pinned; any atomic strategy passes. |

## F. Libraries, schedules, operations (Ch. 13–15)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 26 | A Celery task configured for crashes ✅ | applied | code | define `app = Celery(..., broker="memory://")` and `send_welcome_email` with `acks_late=True`, `reject_on_worker_lost=True`, `autoretry_for=(ProviderTimeout,)`, `max_retries=5`, `retry_backoff=True` and an idempotency key argument (Ch. 13.2, "Try it: read the config"); the test inspects the options and runs it once in eager mode | Celery config and eager run tested; one bare assert on task name; Celery presence matters. | Option values pinned; optional: compare with arq or RQ. |
| 27 | Parse a cron expression ✅ | applied | code | `Cron("*/15 9-17 * * 1-5")` (Ch. 14.1): `parse_field` with `*`, lists, ranges, steps; `next_run(after)` in a given `ZoneInfo`; invalid fields raise `ValueError` naming the field | Parse and next-run tested with edge rules (day-or-weekday); no bare asserts. | Parsing approach free; stretch: names (MON, JAN) and L, W extensions. |
| 28 | When does it run next? ✅ | drill | trace | `⚠ HAND-TRACE` 5 cron lines and a start time, including a daily 02:30 job on a DST change day in `Europe/London`; write the next run time (Ch. 14.2, "Try it: next run"); confirm by running when writing | Needs the chapter's cron module, so I could not re-run it; DST cases are the likeliest to hide a wrong line. | Exact line match; add a time-zone variant. |
| 29 | How many workers? ✅ | drill | code | `workers_needed(arrival_per_s, seconds_per_job, target_utilisation=0.7)` from Little's law, and `admit(queue_length, limit)` for backpressure (503 + `Retry-After`) (Ch. 15.3–15.4) | Little's law and backpressure covered; 2 bare asserts; float trap is tested. | Formula pinned; optional: add queue-length targets. |

## G. Project (Ch. 16)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 30 | An e-mail and report worker that survives crashes ✅ | challenge | code | `assessment = "build"`. The p018 queue, the p022 e-mail handler, the p025 report handler, retries with dead letters, and `GET /jobs/{id}` status in a small FastAPI app (`TestClient`). Tests "kill it everywhere": crash points in both handlers, duplicate deliveries, a provider outage that ends in `dead` then a redrive; final state: one e-mail per user, each report file complete and identical to a clean run | Project suite has 7 bare asserts and checks crash behaviour with kill points; good coverage; timeline of jobs fixed. | Any design passes since API and worker are tested by behaviour; second level: add metrics and /health. |

## Module summary

- Bare asserts in 18 of 30 problems; worst: p018 (9 of 37), p004 (8), p021, p030 (7 each), p024. Start there.
- Real sleeps and threads in p012, p015, p019 (conftest) may flake on slow machines; use injected clocks where possible.
- Trace rows p009, p020, p028 need chapter modules and were not re-run; p011 and p023 verified by running.
- All hint files have only 2 hints (p030 has 3); a third, near-pseudocode hint would help on the queue problems p018, p019, p021.

## Counts check

Tiers: drill 1, 2, 3, 5, 8, 11, 14, 25, 28, 29 (10); applied 4, 6, 7, 10, 15, 17, 18, 20, 21, 24, 26, 27 (12); deep 9, 12, 13, 16, 19, 23 (6); challenge 22, 30 (2). Total 30.
Kinds: trace 1, 9, 11, 20, 23, 28 (6); explain 5, 14, 17 (3); code 21.

## Risks and open questions

- Thread tests (p012, p019) must not depend on scheduling luck: use a `threading.Barrier` to start threads together and assert only invariants (loader calls == 1, no double claim).
- p028's DST answer must be produced by running the reference with `zoneinfo`; Windows needs the `tzdata` package (already a dependency on win32).
- MiniRedis differs from Redis in performance and in having no persistence; `problem.md` of p004 lists exactly which behaviours match real Redis.
