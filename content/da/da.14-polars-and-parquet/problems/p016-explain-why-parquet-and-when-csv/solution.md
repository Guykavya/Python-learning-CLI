## Approach

Answer the five parts in order. A good answer connects every claim to the **layout**: because columns are stored separately, a reader can skip columns; because each block has min and max, it can skip blocks; because the file is typed and compressed, it is small and needs no parsing. For CSV, name the real strengths (readable by anyone, simplest format), not a straw man.

## The five parts, in short

1. **Contents.** Row groups (blocks of rows), inside each one a chunk per column (compressed pages), and a footer with the schema (names and types), the row counts and min/max statistics.
2. **Three reasons.** Column pruning (read 2 of 20 columns); statistics let a filter skip whole row groups; typed binary values with compression give smaller files and no text parsing or type guessing.
3. **CSV still right.** A small file a person opens in a text editor or spreadsheet; exchange with a partner or a tool that only reads CSV; a quick append or a diff in version control.
4. **Partitioned.** Folders `column=value` so a filter on that column opens only the matching folders; bad for a column with very many distinct values (one tiny file per value) or one you never filter on.
5. **Recommendation.** Store the master table as (partitioned) Parquet with explicit types, and export small CSVs for people when needed.

## Complexity

Not a code problem: what matters is the cost model. A CSV scan costs the bytes of the whole file; a Parquet query costs the bytes of the needed column chunks in the surviving row groups.

## Another way

Mention the middle ground: a database such as DuckDB or SQLite when you need updates and several writers; Parquet is built for write-once, read-many analysis, not for editing single rows.
