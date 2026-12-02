# Validate the eval cases

Chapter section 2.3. A wrong gold answer makes every later number meaningless, so check the dataset **before** using it. `EvalCase` is given in `starter.py`: `id`, `question`, `answerable` (bool), `gold_doc`, `gold_phrase`, `tags`, `source`. Write `validate_cases(cases, docs)` returning a list of problem strings (empty = all good). `docs` is a list of dicts `{"id", "title", "sections": [(heading, text), ...]}`; the text of a document is its section texts joined with a space, compared in **lower case**.

For each case, in order, report **every** problem that applies, each starting with `"{case.id}: "`:

1. an id already seen: `duplicate id`;
2. a question that is empty or whitespace: `the question is empty`; otherwise a question that does not end with `?`: `the question does not end with '?'`;
3. an **answerable** case: missing `gold_doc` or `gold_phrase`: `an answerable case needs gold_doc and gold_phrase`; else `gold_doc` not among the documents: `gold document 'x' does not exist` (with the real id, in `!r` form); else the lower-cased `gold_phrase` not inside that document: `the gold phrase 'x' is not in <doc id>`;
4. an **unanswerable** case that has a `gold_doc` or `gold_phrase`: `an unanswerable case must not have a gold answer`.

## Example

```text
EvalCase("q1", "How long?", True, "returns", "40 days")   with "30 days" in the returns document
-> ["q1: the gold phrase '40 days' is not in returns"]
```
