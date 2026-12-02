# Why evaluate retrieval separately?

Chapter section 3.1. This problem is the module's `explain` assessment. Your question-answering system scores 0.61 on "answer is correct" over 44 cases. A colleague says: "Let's try a bigger model for the answers." You suspect that is the wrong first move.

The chapter splits the pipeline in two: **retrieval** (find the passages that contain the answer) and **generation** (turn them into an answer, or refuse). It scores retrieval with `retrieval_hit` (is the gold passage among the retrieved ones?), which needs only ids, no judge. Its 2×2 table for the answerable cases of the Kestrel library:

| | answer correct | wrong or refused |
|---|---|---|
| retrieval hit | 31 | 18 |
| retrieval miss | 0 | 7 |

Write in `answer.md` (about 200 to 300 words) why you would evaluate retrieval **separately**, what the table says about where to work first, and what each cell tells a colleague who wants to improve the system.
