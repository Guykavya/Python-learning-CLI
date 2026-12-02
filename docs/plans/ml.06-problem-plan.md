# Problem plan: ml.06 MLOps (30 problems)

Rules: [README.md](README.md), table format of [dsa.07-problem-plan.md](dsa.07-problem-plan.md), **ml track notes M1–M5 in
[ml.01-problem-plan.md](ml.01-problem-plan.md)**. Function style. Ids `ml.06.p001`…`p030`.
**Mix:** 9 drill, 13 applied, 6 deep, 2 challenge. **Kinds:** 22 code, 4 trace, 4 explain.
**assessment:** explain = p027, trace = p025, fix = p022, build = p030.
**★ core set (12):** p2, p4, p5, p6, p9, p14, p19, p22, p24, p27, p28, p30.

## Testing notes

- **No torch in this module.** Models are scikit-learn pipelines on the chapter's synthetic customers (`make_customers(n, seed, spend_shift,
  premium_boost, concept)`, copied into `conftest.py`). sklearn + pandas + mlflow fit under the cap without torch (VmPeak 860 MB at import).
- **MLflow (3.x):** the plain file store (`file:` URI, `./mlruns`) now raises "filesystem tracking backend is in maintenance mode" unless
  `MLFLOW_ALLOW_FILE_STORE=true`. Use SQLite: `mlflow.set_tracking_uri("sqlite:///" + (tmp_path / "mlflow.db").as_posix())`.
  Measured under the cap: params + metrics + step history + `log_dict` + `search_runs(output_format="list")` 4.6 s, VmPeak 735 MB;
  plus a pickled `LogisticRegression` via `log_artifact` and `download_artifacts` 5.4 s, VmPeak 930 MB.
  **`mlflow.sklearn.log_model` fails under the cap** ("failed to map segment from shared object") → never use mlflow model flavours in
  tests; log a pickle with `log_artifact`. Params come back as **strings** (`{'lr': '0.1', 'C': '1.0'}`), metrics as floats: p7 and p8 use this.
- **DVC 3.67:** the CLI works in `tmp_path` (`dvc init --no-scm`: 0.8 s; `dvc add data.csv`: 1.0 s, 74 MB). The `md5` in a `.dvc` file is the
  plain md5 of the file's bytes (checked with LF and CRLF files). The `.dvc` file is YAML: `outs: [{md5, size, hash: md5, path}]`.
  Problems reimplement the logic; at most one test (p10) also compares with the real CLI, found next to `sys.executable`
  (`Path(sys.executable).with_name("dvc")`, `dvc.exe` on Windows), skipped per test only if missing.
- **Docker is never run.** p21 lints Dockerfile text.
- FastAPI with `TestClient`; the model is injected into `create_app(model, reference)` (R1). fastapi + sklearn VmPeak not measured
  (expect < 900 MB; check on the first serving problem).
- Reuse the chapter's names: `file_sha256`, `RunHandle`, `tracked_run`, `reproduce`, `reproduce_mlflow`, `ContentStore`, `auc_gain`, `ece`,
  `p95_latency_ms`, `gate`, `bucket(customer_id, salt)`, `Customer`, `BatchRequest`, `reimplemented`, `assert_parity`, `psi_numeric`,
  `psi_categorical`, `Reference`, `drift_report`, `data_checks`, `read_prediction_log`, `first_alert_day`, `should_promote`, `train_and_track`.

## A. Why MLOps: reproducibility (Ch. 1)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Why the same code gives two answers | drill | explain | seeds, data version, library versions, hidden state, code version; checklist of 5 sources | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |
| 2 | Hash a data file | drill | code | `file_sha256(path, n)` reads in chunks; equals `hashlib.sha256(bytes)` on a 3 MB file; LF and CRLF files differ; first `n` hex characters | tracemalloc/chunk-size check is fragile and 64 byte chunk read is pinned: assert on max read size only, not memory; edge case to add: add an empty file and a file larger than the chunk size | accept sha256 or any stated hash with chunking |
| 3 | An environment fingerprint | drill | code | `env_record(packages)` → Python version, platform, versions via `importlib.metadata`; a missing package gives `None`, not an exception | edge case to add: add a missing-package case | accept importlib.metadata or pip freeze text |

## B. Experiment tracking (Ch. 2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 4 | A run record by hand | applied | code | `tracked_run(root, name, params, data_file)` writes `run.json` (params, metrics, data hash, env) in a new run folder; returns a `RunHandle`; two runs never share a folder | edge case to add: add a failing run | accept json lines or one json per run |
| 5 | Reproduce a past run | applied | code | `reproduce(root, run_id, data_path)` refits from the record and returns the same metrics; a changed data file raises `ValueError` naming both hashes | edge case to add: add a changed data hash that must refuse | accept dry-run or real run |
| 6 | MLflow: log and search | applied | code | SQLite backend in `tmp_path`; log params, a metric per step, a dict artifact; `best_run(experiment, metric)` via `search_runs(output_format="list")` | needs real mlflow import (not the offline fakes): check it runs under the 1 GiB cap or fall back to a fake tracker; edge case to add: add a nested-run and a missing-metric case | allow a minimal local tracker fake so learners without mlflow can still pass the logic; accept mocked tracking or a local file store as the statement allows |
| 7 | What MLflow gives back | drill | trace | `⚠ HAND-TRACE` after logging `lr=0.1`, `epochs=3`, `use_bias=True` and a loss at steps 0–4, print the params dict and the latest metric; types matter (strings); verify the exact `True` spelling by running it | expected.txt is not re-run by me (needs torch or a heavy library); regenerate it once and diff, since hand-traces have shipped wrong before | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 8 | Reproduce from MLflow | deep | code | `reproduce_mlflow(run_id, data_path, tracking_uri)` converts params back to their types, checks the data-hash tag, loads the pickled model artifact; predictions equal the original | edge case to add: add a changed data hash that must refuse | accept dry-run or real run; offer an optional harder variant |

## C. Versioning data and pipelines (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 9 | A content-addressed store | applied | code | `ContentStore(root).put(path)` → md5; stored at `ab/cdef…`; the same content is stored once; `get(md5, dest)` restores bytes; unknown hash raises | edge case to add: add a duplicate put and a corrupted object | accept sharded or flat layout |
| 10 | The `.dvc` pointer file | drill | code | `write_pointer(path)` / `read_pointer(dvc_file)` with `outs: [{md5, size, hash, path}]`; md5 equals DVC's (plain md5); one test compares with real `dvc add` in `tmp_path` | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add a changed-content detection | accept yaml or json-like text |
| 11 | Which stages rerun? | deep | trace | `⚠ HAND-TRACE` a 4-stage `dvc.yaml` (deps/outs) and a lock file; one input file changed; print the stages that rerun, in order | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 12 | Stage planning | challenge | code | `stages_to_run(stages, current_hashes, lock)`: changed deps rerun and everything downstream; topological order; a cycle raises naming a stage on it | 11 exact == checks on floats or lists; edge case to add: add a diamond dependency and a cycle; only 3 hints for a challenge: add a staged ladder | accept any topological order that respects dependencies; exact comparisons pin one float order; use approx; offer an optional harder variant |

## D. Registry, promotion, safe release (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 13 | A registry with aliases | drill | trace | `⚠ HAND-TRACE` a sequence of `register`, `set_alias("champion")`, `promote`, `rollback` on the chapter's tiny registry; print versions and aliases after each | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 14 | The promotion gate | applied | code | `gate(champ, cand, X, y, min_gain, max_ece, max_latency_ms)` → (bool, reasons); every failing rule appears in `reasons`; latency measured with an injected clock | bare assert ok is False: name the gate rule that should reject (metric, size or latency); edge case to add: add an exactly-equal metric (tie) | accept strict or non-strict compare only as stated |
| 15 | Bootstrap gain | deep | code | `auc_gain(y, p_champ, p_cand, n_boot, seed)` paired bootstrap; identical models → interval [0, 0]; `should_promote` needs the lower bound > `min_gain` | imports sklearn roc_auc_score: provide a numpy AUC or fixture so it runs without sklearn; edge case to add: add a fixed-seed repeat and a tiny sample | accept any resample count; check intervals not exact values; offer an optional harder variant |
| 16 | Stable canary buckets | applied | code | `bucket(customer_id, salt)` → 0–99 from sha256, not `hash()`; ~10% for a 10% canary over 10,000 ids; the same bucket in a child process with a different `PYTHONHASHSEED` (`sys.executable`) | edge case to add: add a bucket-boundary case and a salt change | accept any stable hash with uniform spread |
| 17 | Shadow, canary or rollback? | drill | explain | when each is the right move; what each one protects against; checklist of 3 cases | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## E. Serving (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 18 | The request schema | drill | code | pydantic `Customer` with ranges, an enum for the plan, extra fields forbidden; through `TestClient` a bad request gets 422 naming the field | bare assert status_code == 422: add message naming the missing validation rule; edge case to add: add a wrong-type and a missing-field case | accept pydantic-style or hand validation |
| 19 | `/predict` and `/predict_batch` | applied | code | `create_app(model)` with `/health`, `/metadata`, `/predict`, `/predict_batch`; batch scores equal single scores; metadata has the model version and data hash | edge case to add: add an empty batch and a batch of one | accept response key order and extra keys |
| 20 | Latency metrics | applied | code | `LatencyRecorder` keeps the last N latencies; nearest-rank p50/p95; `/metrics` returns the chapter's text format | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add a single-sample list and an unsorted list | accept nearest-rank or interpolated percentile if stated |
| 21 | Review a Dockerfile | deep | code | `dockerfile_problems(text)` → list of rule ids: base image `latest` or no tag, requirements copied after the code (cache busting), running as root, no `--no-cache-dir`, model baked from a path outside the context; 6 Dockerfiles in the test; Docker is not run | two bare asserts and 15 exact == checks on finding lists: use set comparison with messages naming each Dockerfile rule; 15 exact == checks on floats or lists | accept any wording of findings if the rule ids match; exact comparisons pin one float order; use approx; offer an optional harder variant |

## F. Training-serving consistency (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 22 | Fix the serving features | applied | code | `assessment = "fix"`; the given serving code re-implements preprocessing with spend in cents and a different column order; `assert_parity(client, frame, offline_scores, atol=1e-5)` fails until fixed (fix by reusing the training pipeline) | bare assert of the /health JSON: say which key is wrong (status or model_version); edge case to add: add a feature order swap | accept dict or array interface |
| 23 | Time leakage | deep | explain | a feature computed with data from after the prediction time; why offline scores look great; how to catch it (point-in-time joins, time splits); checklist of 4 points | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |

## G. Monitoring and drift (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 24 | PSI for a numeric feature | drill | code | `psi_numeric(ref, cur, edges, eps)` with edges from the reference quantiles; identical samples → 0; a hand-checked 3-bin case | bare assert recomputes PSI inline: add message and a hand-computed constant for one bin; edge case to add: add a zero-count bin (needs eps) | accept any eps and binning from given edges |
| 25 | PSI by hand | applied | trace | `assessment = "trace"`; `⚠ HAND-TRACE` 3 bins with reference shares 0.5/0.3/0.2 and current 0.3/0.3/0.4: each term and the total (`:.4f`) | expected.txt matches a real run of the snippet (checked); add a mistakes line for the most likely off-by-one or rounding slip | print format is pinned, so say in problem.md whether trailing spaces and float digits are compared; add a variant with changed inputs as a second answer file |
| 26 | PSI for categories, including new ones | applied | code | `psi_categorical(ref_shares, cur_values, eps)`; a category unseen in the reference is counted, not dropped; eps avoids `log(0)` | edge case to add: add a zero-count bin (needs eps) | accept any eps and binning from given edges |
| 27 | Drift is not damage | deep | explain | `assessment = "explain"`; input drift vs performance decay; delayed labels; why to watch outcomes and scores too; checklist of 4 points | self-checked only (no auto rubric): turn the solution checklist into 4-5 tick boxes with a pass line | accept prose or a worked numeric example; add a stretch question that applies the same idea to a second setting from the chapter |
| 28 | The first alert day | applied | code | `drift_report(ref, window, scores, min_rows, psi_alert)` per day and `first_alert_day(statuses, consecutive)`; small windows are "insufficient", not alerts; drift injected from day 15 alerts on day 15–17 | 1 assert message(s) under 30 chars do not name the mistake; edge case to add: add a day just below the threshold | accept thresholds as arguments |

## H. CI for ML (Ch. 8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 29 | Data checks before training | applied | code | `data_checks(d, ref, max_null, leak_corr)` → list of failures: missing or extra columns, null share above the limit, a column correlated > 0.95 with the target (leak) | imports pandas (never with torch): ok, but 12 exact == checks on issue lists pin message wording; compare rule ids; 12 exact == checks on floats or lists; edge case to add: add a column with all nulls | accept returning issues list or raising; exact comparisons pin one float order; use approx |

## I. Project: deploy and monitor a model as a service (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 30 | Build: model service with drift monitoring | challenge | code | `assessment = "build"`; `train_and_track` (MLflow, SQLite in `tmp_path`) → `create_app` → JSONL prediction log → `read_prediction_log` → `drift_report`; the test sends 30 days of traffic with `spend_shift` from day 15 and expects the first alert on day 15–17, and `reproduce` of the tracked run to give the same scores; ≤ 20 s | needs pandas and mlflow together, near the 1 GiB cap: measure peak VmPeak and keep 3 short asserts descriptive; edge case to add: add a drift-alert after a shifted batch | accept any web layout that the TestClient hits; offer an optional harder variant |

## Module summary

- Bare asserts in p014, p018, p021 (two), p022, p024: add messages first.
- p006 and p030 need real mlflow and pandas near the 1 GiB cap; p015 needs sklearn; p029 exact-matches issue lists (12 comparisons).
- p002 tracemalloc/chunk-size check is fragile; p004, p010, p016, p021 use time or subprocess; widen margins.
- Traces p011, p013, p025 verified by running; p007 imports mlflow and was not.
- Review depth: AST scan plus skim.

## Counts check

Tiers: drill 1, 2, 3, 7, 10, 13, 17, 18, 24 = 9; applied 4, 5, 6, 9, 14, 16, 19, 20, 22, 25, 26, 28, 29 = 13; deep 8, 11, 15, 21, 23, 27 = 6;
challenge 12, 30 = 2. Total 30.
Trace (4): 7, 11, 13, 25. Explain (4): 1, 17, 23, 27. Code: 22. One of each assessment: 27, 25, 22, 30.

## Risks and open questions

- p30 combines MLflow + sklearn + FastAPI + pandas: VmPeak could pass 1 GiB. Measure the reference first; if it fails, track with the
  hand-made run record (p4) instead of MLflow in the build.
- p10's real-DVC test needs the `dvc` executable; on a machine without it that one test is skipped (others still run).
- MLflow prints progress bars ("Downloading artifacts") to stderr: harmless, but pass `MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR=false` in conftest if noisy (not verified).
