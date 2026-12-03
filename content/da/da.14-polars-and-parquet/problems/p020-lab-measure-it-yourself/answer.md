# Model answer (no numbers: yours are the only valid ones)

**The shape your results should have** (check your own numbers against these *directions*, not against any value):

- **Size.** The Parquet file is clearly smaller than the CSV. Reasons: values are stored per column and compressed (similar values sit next to each other), numbers are binary rather than text digits (an `Int64` is 8 bytes, not up to 20 characters plus a comma), and low-cardinality text such as `country` is dictionary-encoded.
- **Polars read_csv against pandas read_csv.** Polars is usually faster on a big file because it parses in parallel on all cores and builds Arrow columns directly; pandas parses mostly on one core. On a small file the gap can disappear (start-up cost dominates).
- **read_parquet against read_csv.** Parquet is much faster to read: there is no text to parse (the bytes are already typed), the file is smaller (less to read from disk) and the columns decode in parallel.
- **Two columns against all columns.** Reading two of five columns is clearly faster than reading all: each column lives in its own chunk, so the other chunks are never touched (**column pruning**). A CSV cannot do this: every line has to be scanned to find the columns.
- **scan + groupby on Parquet against on CSV.** The lazy plan reads only the three needed columns from Parquet (projection pushdown); on a CSV it still has to read and tokenise every line.
- **Growth with the row count.** The size and read gaps stay roughly constant in ratio or grow a little, because both sides are linear in the rows; very small inputs show noise and fixed start-up costs.

**Measurement mistakes** worth naming (any one is enough): timing a single run; the first run reading from a cold disk and later runs from the cache; timing file creation together with reading; comparing pandas that returns a result with Polars that has not collected (a lazy query timed without `collect()` measures nothing); running while another heavy program uses the CPU. The script takes the best of three runs, builds the files before timing, and calls `collect()` inside the timed function.

**Self-check list** (observable results, no numbers):

- [ ] Your two runs of step 1 differ a little but the ordering of the lines is the same.
- [ ] Parquet size < CSV size.
- [ ] `read_parquet` (all) < `polars read_csv`.
- [ ] `read_parquet` with 2 columns < `read_parquet` with all columns.
- [ ] Each of the five sentences contains one of your own numbers and a reason, not just "Parquet is better".
- [ ] You wrote down your machine and library versions.

**Checklist: your answer should mention**
- [ ] ★ your own measured numbers (repeated at least twice) with the machine and versions
- [ ] ★ a reason from the layout for each gap (typed binary columns, compression, column pruning, parallel parsing)
- [ ] column pruning explains why reading fewer columns from Parquet is faster, and a CSV cannot do it
- [ ] how the gaps change with the row count
- [ ] one measurement mistake (single run, warm or cold cache, lazy query not collected)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
