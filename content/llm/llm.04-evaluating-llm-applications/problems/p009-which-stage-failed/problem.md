# Which stage failed?

Chapter section 3.3. For every case, say **what went wrong**, so you know where to work. `EvalCase` is given. Write `diagnose(case, retrieved_doc_ids, correct, refused)` returning one of six labels:

- `retrieved_doc_ids`: the document ids of the retrieved sources (a list or set); `correct`: the answer contains the gold phrase; `refused`: the system said it could not find the answer;
- **unanswerable** case: `"correct_refusal"` if it refused, else `"false_answer"`;
- **answerable** case: if `correct` → `"ok"` (a correct answer is correct); else if its `gold_doc` is **not** among the retrieved documents → `"retrieval"`; else if it refused → `"false_refusal"`; else (it answered, the document was retrieved, the answer is wrong) → `"generation"`.

## Example

```text
answerable, gold_doc "warranty", retrieved ["shipping"], answer wrong, refused     ->  "retrieval"   (the passage never reached the answerer)
answerable, gold_doc "warranty", retrieved ["warranty"], answer wrong, refused     ->  "false_refusal"
```
