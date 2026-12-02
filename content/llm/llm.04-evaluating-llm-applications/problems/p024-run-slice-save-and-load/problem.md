# Run, slice, save and load

Chapter sections 3.2 and 3.4. An evaluation run is a **record**: what was asked, what the system answered, how it scored, on which dataset and with which settings. `starter.py` gives you the chapter's `EvalCase`, `dataset_hash`, `score_case` (all the answer metrics) and `wilson_interval`. Write:

- `run_eval(system, cases, docs, label="run")`: for each case, `result = system.answer(case.question)` and one row `{"id", "tags" (a list), "answerable", "answer", "refused", "retrieved", "scores": score_case(case, result, chunk_text, doc_text)}`, where `chunk_text = {chunk.id: chunk.text for chunk in system.chunks}` and `doc_text = {doc id: its section texts joined with a space}`. Return `{"label", "config": asdict(system.cfg), "dataset_hash": dataset_hash(cases), "n", "cases": rows}`;
- `values(run, metric, tag=None)`: `{case id: score}` for the rows where `scores[metric]` is not `None` (a metric that does not apply, such as retrieval on an unanswerable case) and, if `tag` is given, `tag` is in the row's tags;
- `summarize(run, tag=None)`: for each metric in `BINARY + ("rr", "token_f1", "support", "latency_ms", "prompt_tokens")` that has values: `{"n", "mean"}`, and for the binary metrics also `"ci"` = `wilson_interval(int(sum(v)), len(v))`; metrics without values are left out;
- `save_run(run, path)` and `load_run(path)`: JSON, so that `load_run(save_run(...))` returns an equal run.

`BINARY` is given. The system under test is the chapter's small question answerer (BM25 + LSA + rank fusion + extractive answer, no model): `system.answer(question)` returns an object with the fields `answer`, `refused`, `retrieved`, `cited`, `prompt_tokens`, `latency_ms`.

**Everything here is fictional and offline.** The system under test is the chapter's small question answerer (no model); the "judge" is a **simulated** grader with biases we set, not a language model.
