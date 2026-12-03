# Explain: why Parquet, and when CSV

Chapter sections 8, 9 and 11. A colleague says: "We store everything as CSV. It works, and everybody can open it. Why would we switch our 50-million-row sales table to Parquet?" Another colleague says: "Parquet is always better, delete the CSVs."

Write an answer in `answer.md` (about 12 to 20 lines) that covers:

1. What a Parquet file **contains** and how it is laid out (columns, row groups, footer, types), in your own words.
2. **Three concrete reasons** why a query on a Parquet file can be faster or cheaper than the same query on a CSV (name the mechanism, not just "it is faster").
3. **Two situations where CSV is still the right choice.**
4. What a **partitioned** dataset adds, and one case where partitioning is a bad idea.
5. A final recommendation for the 50-million-row table, in two sentences.

Do not look at the chapter while you write. Then compare with the model answer and rate yourself.
