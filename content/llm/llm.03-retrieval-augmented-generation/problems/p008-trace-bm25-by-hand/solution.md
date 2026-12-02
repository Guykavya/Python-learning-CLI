## Walk-through

| term | df | idf |
|---|---|---|
| red, apple | 2 | ln(1 + 1.5/2.5) = ln 1.6 = 0.470 |
| green, car | 1 | ln(1 + 2.5/1.5) = ln(8/3) = 0.981 |

All lengths are 2, so each matching term adds exactly its IDF. "red apple": document 0 has both (0.940), documents 1 and 2 have one each (0.470); the tie keeps 1 before 2. "green car": documents 1 and 2 each match one rare term (0.981); document 0 scores 0 and is left out.

## The lesson

Rare terms are worth more: a match on `green` (in one document) says more than a match on `red` (in two). With equal lengths and single occurrences, BM25 reduces to "add the IDF of the matched terms"; the `k1` and `b` parts only matter when counts and lengths differ (problem p010).
