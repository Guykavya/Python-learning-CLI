A Parquet file is not a compressed CSV: it stores the table **by column**. The rows are cut into **row groups**; inside each row group every column has its own **chunk** of compressed pages; at the end a **footer** holds the schema (column names and types), the row counts and, for each chunk, statistics such as the minimum and maximum. Because the schema is in the file, a date stays a date and an integer stays an integer.

Three reasons a query is cheaper than on CSV:

1. **Column pruning.** A query that needs 2 of 20 columns reads only those 2 column chunks. A CSV stores whole lines, so every byte must be read and scanned to find the columns.
2. **Skipping row groups.** A filter such as `id > 90` can be answered from the footer: a row group whose maximum is below 90 is never read (predicate pushdown). This works best when the data is sorted or clustered on that column.
3. **Typed and compressed.** Values are stored as binary numbers with compression and dictionary encoding, so the file is much smaller and no text has to be parsed or guessed (a CSV reader must infer types and can fail on a bad value late in the file).

CSV is still the right choice when:

- the file is small and a human opens it in a text editor or a spreadsheet, or it is diffed in version control;
- you exchange data with a person or a tool that only reads CSV, or you need to append or fix a line by hand.

A **partitioned** dataset adds folders such as `country=DE/`, so a filter on that column opens only the matching folders and skips the other files without even looking inside. It is a bad idea for a column with thousands of distinct values (for example the order id): you get thousands of tiny files and the overhead of opening them is larger than the saving.

Recommendation for the 50-million-row table: store the master copy as typed Parquet, partitioned by a low-cardinality column that queries filter on (for example month), and export small CSV extracts when a person or a partner needs them.

**Checklist: your answer should mention**
- [ ] ★ column pruning: only the needed columns are read, which a CSV cannot do
- [ ] ★ the layout: row groups, column chunks and a footer with schema and statistics
- [ ] row groups can be skipped from min/max statistics (predicate pushdown)
- [ ] typed, binary and compressed: smaller, and no text parsing or type guessing
- [ ] CSV still wins for small, human-readable or exchanged files
- [ ] partitioned folders skip whole files; bad for a high-cardinality column

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
