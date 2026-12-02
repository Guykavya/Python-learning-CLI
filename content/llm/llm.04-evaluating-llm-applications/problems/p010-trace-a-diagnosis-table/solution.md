## Walk-through

| record | kind | decision | label |
|---|---|---|---|
| r1 | normal | correct | ok |
| r2 | paraphrased | not correct; `returns` not retrieved | retrieval |
| r3 | normal | not correct; retrieved; refused | false_refusal |
| r4 | paraphrased | not correct; retrieved; answered | generation |
| r5 | unanswerable | answered | false_answer |
| r6 | unanswerable | refused | correct_refusal |

## The lesson

One label per record, counted in total and per slice: the paraphrased cases fail in **both** stages (one retrieval miss and one wrong answer despite retrieval), which is the pattern the chapter found (paraphrases never get a correct answer even when retrieved). The unanswerable row shows both sides of refusing in one place.
