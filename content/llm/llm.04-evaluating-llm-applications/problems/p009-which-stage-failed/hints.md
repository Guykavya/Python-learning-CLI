## Hint 1

Start with the case kind: unanswerable cases have only two outcomes. For answerable cases the order of the questions matters: a correct answer first, then "was the right document retrieved?", then "did it refuse?".

## Hint 2

```text
if not answerable: refused -> correct_refusal else false_answer
if correct: ok;  if gold_doc not in retrieved: retrieval;  refused -> false_refusal else generation
```
