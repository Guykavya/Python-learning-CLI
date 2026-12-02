# An evaluation suite with a CI gate

Chapter section 9 (the module project). This problem is the module's `build` assessment. Build the command-line tool that a team runs on every change to the question-answering system: it records a **baseline**, then **checks** a candidate against it and exits non-zero when the change must not merge. `starter.py` gives the chapter's pieces (`EvalCase`, `load_jsonl`, `dataset_hash`, the answer metrics, `wilson_interval`, `bootstrap_ci`, `paired_difference`, `sign_test_p`, `run_eval`, `summarize`, `compare_runs`, `gate`, `save_run`, `load_run`). You write

`main(argv, factory, docs)` returning the exit status (an `int`); `factory(config_dict)` builds the system under test (the tests pass `lambda cfg: RagSystem(DOCS, Config(**cfg))`), `docs` are its documents:

- **`baseline --dataset cases.jsonl --out base.json [--config JSON] [--label NAME]`**: load the cases, run the system built with the config (default `{}`), save the run to `--out`, print one line `f"{label}: {n} cases, dataset {hash} | ok 0.61, retrieval_hit 0.81, false_answer 0.25, wrong_refusal 0.36"` (the four means with two decimals, only those present) and return 0;
- **`check --dataset cases.jsonl --baseline base.json [--config JSON] [--accept m1,m2]`**: run the candidate, print `f"candidate: {n} cases | ..."` (the same four means), then call `gate(baseline, run)`. A `ValueError` from the gate (different dataset) prints `FAIL: <message>` and `GATE: BLOCKED` and returns 1. Otherwise, for every failure whose **first word** is an accepted metric print `ACCEPTED: <failure>` (it does not block); print `FAIL: <failure>` for the others and `WARN: <warning>` for each warning; finish with `GATE: passed` (return 0) or `GATE: BLOCKED` (return 1).

The tests run it on the chapter's Kestrel library: an unchanged system passes; a change that makes the system refuse too much (`min_coverage` 0.6) is blocked with a reason naming `wrong_refusal`; the same change with `--accept ok,wrong_refusal` passes with `ACCEPTED` lines; a change that hurts retrieval (`top_k` 1) is blocked by the hard limit on `retrieval_hit`; and a dataset with different questions is refused.

**Everything here is fictional and offline.** The system under test is the chapter's small question answerer (no model); the "judge" is a **simulated** grader with biases we set, not a language model.

## What to hand in besides the tests (chapter section 9.5)

The four runs of the chapter's section 9.4 on your own questions (baseline, a safe change, a bad change, a "clever" change that wins one metric by losing another) and a paragraph on which of them your gate got right.
