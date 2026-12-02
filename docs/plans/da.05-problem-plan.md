# Problem plan: da.05 Data cleaning and missing-data reasoning (40 problems)

Rules: [README.md](README.md) (shared rules R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style (`from solution import f`). Ids `da.05.p001` … `p040`, folder `pNNN-slug`.

**Mix:** 13 drill, 14 applied, 10 deep, 3 challenge. **Kinds:** 30 code, 6 trace, 4 explain.
**assessment:** explain = p028, trace = p032, fix = p039, build = p040.
**★ core set (write first, 16):** p002, p005, p010, p016, p020, p024, p026, p027, p028, p030, p032, p034, p035, p037, p039, p040.

**Testing notes**

- The chapter's worlds: a messy **survey** with a known truth (`make_survey`, Ch. 1.2), a **population** where everything
  is known (`make_population`, Ch. 8.2) and the **air-quality** project (`make_air`, Ch. 13). Tests use small inline
  frames for exact checks, and a seeded generator in `conftest.py` (a trimmed copy of the chapter's) for the
  missing-data simulations (R1, R3).
- **Known truth is the key testing idea of this module:** the test keeps the clean truth, makes a messy copy, passes
  the messy copy to the solution and compares the result with the truth (Ch. 12.3).
- Missing-data simulations (p027, p029, p030) never assert exact numbers from random draws. They assert a **direction
  with a margin** (e.g. "complete-case mean is at least 5% above the truth under MNAR") on n ≥ 5,000 and check it
  holds on 3 seeds when the problem is written.
- Regex: every pattern problem has a table of 10–15 cases including the edge cases named in the chapter. p014 runs the
  solution in a subprocess with a 2-second limit on an adversarial input.
- pandera **0.36** with pandas 3.1.1 (measured 2026-11-18): `import pandera.pandas as pa` (the chapter's form);
  eager `validate` raises `pa.errors.SchemaError`; `validate(lazy=True)` raises `pa.errors.SchemaErrors` whose
  `failure_cases` has columns `schema_context, column, check, check_number, failure_case, index`; check names print as
  `in_range(18, 75)`, `isin(['Pune', 'Delhi'])`, `field_uniqueness`. `DataFrameModel` works.
- Also measured: `str.replace(r"\D", "", regex=True)` on `"+91 98765-43210"` → `"919876543210"`; `str.extract` with
  named groups returns a frame with those column names.
- Traces print `.tolist()`, `int()`, `round(float(x), 2)`; never a frame repr (R3).

## A. Cleaning as analysis: the audit (Ch. 1–2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | A change log ✅ | drill | code | `log_step(log, name, before, after, note="")` appends `{step, rows_before, rows_after, dropped, note}`; `show_log(log)` returns the text table; dropped never negative | 2 of 14 asserts have no message; add text naming the likely mistake (line-level hints). | Tests sort before comparing, so any valid order passes; add an optional variant that requires a stable order. |
| 2 | The audit ✅ | applied | code | `audit(df)` → one row per column: dtype, missing, unique, top values, and `suspect_text` (count of values in a number-like text column that do not parse); checked against direct pandas calls | 2 of 18 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |
| 3 | Four rules before any code ✅ | drill | explain | Ch. 1.1: keep the raw data, log every step, decide with the question in mind, check against something known; checklist with those four + "never fix by hand in the file" | answer.md is a model answer only; add a 3-5 point marking checklist so self-marking is consistent. | Free-form answer, so any valid wording works; add an optional extension question for stronger learners. |

## B. Inconsistent formats and fake values (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 4 | One city, five spellings ✅ | drill | code | `standardise_city(s, mapping)` strips, case-folds, then maps; unmapped values returned as a sorted list; NA stays NA | 3 of 16 asserts have no message; add text naming the likely mistake (line-level hints). | Several valid routes (loop, vectorised, library) pass the tests; add an optional large-input case to reward the faster one. |
| 5 | Incomes stored as text ✅ | applied | code | `parse_income(s)` with the rules of Ch. 3.2 copied into `problem.md` (`"45k"`, `"₹45,000"`, `"45000/-"`, `"forty"` → NA, …); 15 cases | 2 of 10 asserts have no message; add text naming the likely mistake (line-level hints). | Numeric checks use tolerance, so loops, vectorised or library routes all pass; add an optional large-input case to reward vectorising. |
| 6 | Sentinel codes ✅ | drill | code | `replace_sentinels(df, codes)` with `codes = {"age": [-1, 999], "income": [0]}` → NA; returns the count replaced per column; other columns untouched | 2 of 12 asserts have no message; add text naming the likely mistake (line-level hints). | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |
| 7 | Three date formats in one column ✅ | applied | code | `parse_signup(s)` detects the format of each value by its pattern (Ch. 3.4) and parses with that format; impossible dates → NA and listed | 4 of 22 asserts have no message; add text naming the likely mistake (line-level hints). | Accepts any valid implementation; add an optional second input shape (Series versus frame, or empty group) as a bonus. |
| 8 | Units ✅ | drill | code | `to_kg(values, units)` for `g`, `kg`, `lb` (factor stated); unknown unit → `ValueError` naming it; case and spaces tolerated | 1 of 8 asserts have no message; add text naming the likely mistake (line-level hints). | Numeric checks use tolerance, so loops, vectorised or library routes all pass; add an optional large-input case to reward vectorising. |
| 9 | What sentinels do to a mean ✅ | drill | trace | `⚠ HAND-TRACE` mean and median of 8 ages containing `-1` and `999`, before and after replacing them with NA; 2 decimals | Expected output verified by running the code; add a per-line walk-through to solution.md and the common wrong line in mistakes.md. | Learners can also check by running the code afterwards; add an optional step to predict the output after changing one input value. |

## C. Regex inside pandas (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 10 | Phone numbers ✅ | applied | code | `clean_phone(s)`: keep digits, drop a leading `91`/`0` when the rest is 10 digits, require a first digit 6–9 (Ch. 4.2 rules), else NA; 15 cases | 2 of 12 asserts have no message; add text naming the likely mistake (line-level hints). | Hint ladder has two hints; add a third, near-solution hint and a starter variant with the skeleton filled in. |
| 11 | Emails: clean, then check ✅ | drill | code | `clean_email(s)` → lower-cased, stripped address or NA if it fails the simple pattern of Ch. 4.3; `"Asha@Example.COM "` → `"asha@example.com"` | 2 of 8 asserts have no message; add text naming the likely mistake (line-level hints). | Accepts any valid implementation; add an optional second input shape (Series versus frame, or empty group) as a bonus. |
| 12 | Pull pieces out of a code ✅ | applied | code | `split_product_code(s)` with `str.extract` and named groups: `"EL-2024-0042"` → `category`, `year` (int), `number` (int); non-matching → NA row | 4 of 12 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |
| 13 | Regex or plain text? ✅ | deep | trace | `⚠ HAND-TRACE` `str.replace(".", "", regex=False)` vs `regex=True`, `str.contains("+1", regex=False)`, `str.count(r"\d")`, on 3 short strings; one call raises (print the exception class name) | Trace is correct (checked by running it); the follow-up questions have no marking note, so add what a good answer to each must say. | Accepts only the exact printed lines; consider allowing whitespace-insensitive comparison and an optional bonus question. |
| 14 | A regex that never finishes ✅ | deep | code | `is_valid_ref(s)` for references like `AB-12-34-56`; the naive pattern with nested quantifiers hangs on a 40-character near-miss; the test runs the solution in a subprocess with a 2-second limit (Ch. 4.5) | Only 3 test functions; add an edge-case test (empty input, ties or missing values) with its own message. | Table-driven cases accept any method; add an optional harder case batch (large or messy input) as a challenge. |

## D. Duplicates (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 15 | Exact duplicates ✅ | drill | code | `drop_exact_duplicates(df)` → `(clean, n_removed)`; rows that differ only in case are **not** exact duplicates | 2 of 9 asserts have no message; add text naming the likely mistake (line-level hints). | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |
| 16 | Duplicates by key ✅ | applied | code | `dedupe_by_key(df, key, order_by)` keeps the latest row per key; returns the removed rows for the log | 4 of 13 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |
| 17 | Which copy survives? ✅ | deep | code | `best_copy(df, key)` keeps the **most complete** row (most non-missing values), ties → latest `updated_at`; checked against a loop | 1 of 9 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |
| 18 | Near duplicates ✅ | challenge | code | `similar_names(names, threshold=0.85)` with `difflib.SequenceMatcher` after normalising (Ch. 5.5); returns sorted pairs; does not compare a name with itself; n = 300 within budget | 1 of 12 asserts have no message; add text naming the likely mistake (line-level hints). | Tests sort before comparing, so any valid order passes; add an optional variant that requires a stable order. |
| 19 | `keep="first"`, `"last"`, `False` ✅ | drill | trace | `⚠ HAND-TRACE` rows kept by `drop_duplicates(subset="id", keep=…)` for the three options on 7 rows; print the kept `row_id` lists | Trace is correct (checked by running it); the follow-up questions have no marking note, so add what a good answer to each must say. | Accepts only the exact printed lines; consider allowing whitespace-insensitive comparison and an optional bonus question. |

## E. Outliers (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 20 | Three rules for suspects ✅ | applied | code | `flag_iqr(x, k)`, `flag_z(x, t)`, `flag_mad(x, t)` returning boolean Series aligned to `x`; NA never flagged; constant column → no flags | 1 of 20 asserts have no message; add text naming the likely mistake (line-level hints). | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |
| 21 | Domain rules first ✅ | drill | code | `flag_impossible(df, rules)` with `rules = {"age": (0, 120), "income": (0, None)}` → boolean frame plus count per rule | 2 of 11 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |
| 22 | What to do with a suspect ✅ | applied | code | `outlier_strategies(s, flags)` → dict of mean and median after keep, remove, cap at the fence, and flag-only; shows that the choice moves the mean | 2 of 15 asserts have no message; add text naming the likely mistake (line-level hints). | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |
| 23 | Outlier or best customer? ✅ | applied | explain | three suspects (a ₹9,00,000 order, age 140, a sensor stuck at the same value for 8 hours); decide and justify; checklist: "domain knowledge first", "flag, do not delete silently", "check the source", "report the effect" | Add a short checklist of required terms and a common vague answer to avoid, since nothing is tested automatically. | Add an optional harder follow-up that applies the idea to a new dataset. |

## F. Missing values: the mechanics (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 24 | Four kinds of "missing" ✅ | drill | code | `to_missing(df, tokens=("", "NA", "n/a", "-"))` turns blanks, whitespace-only text and tokens into real NA; numbers untouched; count per column | 2 of 14 asserts have no message; add text naming the likely mistake (line-level hints). | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |
| 25 | Missing values do not equal anything ✅ | drill | trace | `⚠ HAND-TRACE` `s == np.nan`, `s.isna()`, `(s > 2).tolist()` with NA, `s.sum()`, `s.mean()`, `value_counts(dropna=False)` on a 5-value Series | Trace is correct (checked by running it); the follow-up questions have no marking note, so add what a good answer to each must say. | Accepts only the exact printed lines; consider allowing whitespace-insensitive comparison and an optional bonus question. |
| 26 | Measure missingness by group ✅ | applied | code | `missing_profile(df, by, col)` → per group: rows, missing, rate; sorted by rate desc; a group with no missing → rate 0 | 2 of 11 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |

## G. Why values are missing (Ch. 8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 27 | Does missingness depend on what I can see? ✅ | deep | code | `missingness_gap(df, col, other)` → mean of `other` where `col` is missing vs present, and the difference; on simulated MAR data the gap is clearly non-zero, on MCAR data close to 0 (margins, 3 seeds) | 1 of 9 asserts have no message; add text naming the likely mistake (line-level hints). | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |
| 28 | MCAR, MAR, MNAR ✅ | deep | explain | `assessment = "explain"`. Explain the three mechanisms with one example each from the survey, and what each does to a complete-case mean; checklist: "missing completely at random", "depends on an observed column", "depends on the missing value itself", "bias", "cannot be proven from the data alone" | No rubric: list the must-mention points and a weak-answer example so the learner can grade honestly. | Allow a diagram or a worked numeric example instead of prose; say so in problem.md. |
| 29 | Make the data go missing ✅ | deep | code | `simulate_missing(pop, mechanism, rate, rng)` for `"MCAR"`, `"MAR"` (by age), `"MNAR"` (high incomes hide more); returns a copy; rate within ±2 points of the target; MNAR complete-case mean below the truth by a margin | Random data is used; confirm the asserted margins hold on several seeds and say so in problem.md. | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |

## H. When dropping or filling changes the answer (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 30 | Two reasonable choices, two answers ✅ | challenge | code | the learning outcome. `two_ways(df)` → mean income by city under (a) complete cases and (b) median fill within age band; returns both tables and the largest difference; on the test data the two answers differ by more than a stated amount, and each matches a slow computation | Random data is used; confirm the asserted margins hold on several seeds and say so in problem.md. | Tests sort before comparing, so any valid order passes; add an optional variant that requires a stable order. |
| 31 | Mean filling shrinks the spread ✅ | drill | code | `fill_with_mean(s)` → `(filled, sd_before, sd_after)`; `sd_after < sd_before` whenever something was filled; nothing missing → identical | 2 of 9 asserts have no message; add text naming the likely mistake (line-level hints). | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |
| 32 | Drop, fill with the mean, fill with zero ✅ | applied | trace | `assessment = "trace"`. `⚠ HAND-TRACE` count, mean and sd (2 decimals) of 8 values with 3 NA under `dropna`, `fillna(mean)`, `fillna(0)` | Expected output verified; add a second, smaller variant of the program so a learner who slipped can retry the same idea. | Offer a harder variant with one extra operation to trace, as an optional stretch. |
| 33 | Which rule when? ✅ | applied | explain | Ch. 9.7 table in your own words for four cases (a sensor gap of one hour, unanswered income question, a product never sold, a test score of an absent student); checklist: "mechanism", "what the gap means", "report both", "never fill a target", "zero only when zero is true" | answer.md is a model answer only; add a 3-5 point marking checklist so self-marking is consistent. | Free-form answer, so any valid wording works; add an optional extension question for stronger learners. |

## I. Validation (Ch. 10–11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 34 | Validation by hand ✅ | applied | code | `validate_table(df, rules)` (Ch. 10.1): each rule a name and a function returning a boolean Series; result is a list of `(rule, n_failed, first_ids)`; passing table → `[]` | Solid; consider adding a mistakes.md entry for the error the tests are most likely to catch. | Frame comparison is strict on dtype; allow check_dtype=False so int and float results both pass where the idea allows it. |
| 35 | A pandera schema ✅ | applied | code | `SCHEMA` (a module-level `pa.DataFrameSchema`) for the survey columns stated in `problem.md`; the test validates one good frame and five bad frames, each bad frame must fail on the stated column | 1 of 4 asserts have no message; add text naming the likely mistake (line-level hints). | Tests sort before comparing, so any valid order passes; add an optional variant that requires a stable order. |
| 36 | Rules across columns ✅ | deep | code | `SCHEMA` with frame-level checks (`last_seen >= signup`, `student` implies `age < 30`); the failing rows' indexes are the stated ones (read from `failure_cases`) | Add a test that the input is not modified, since mutating the caller's data is a likely mistake. | Tests sort before comparing, so any valid order passes; add an optional variant that requires a stable order. |
| 37 | Quarantine instead of crashing ✅ | deep | code | `split_valid(df, schema)` → `(valid, quarantine)`; quarantine rows carry a `reasons` column built from lazy `failure_cases`; valid + quarantine = all rows; schema-level failures (missing column) still raise | 1 of 9 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |
| 38 | What does lazy validation report? ✅ | deep | trace | `⚠ HAND-TRACE` the `(column, check)` pairs of the measured example in Testing notes for a different 4-row frame; print sorted pairs | Expected output verified; add a second, smaller variant of the program so a learner who slipped can retry the same idea. | Offer a harder variant with one extra operation to trace, as an optional stretch. |

## J. A pipeline you can trust, and the project (Ch. 12–13)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 39 | Fix the pipeline that changes on every run ✅ | deep | code | `assessment = "fix"`. Given `clean(df, log)` that converts grams to kg **in place** each run, appends to a module-level log, and fills NA in the caller's frame; tests: running twice gives identical output (idempotence, Ch. 12.4), the input frame is unchanged, the log is only the passed one | 1 of 9 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |
| 40 | A documented cleaning pipeline ✅ | challenge | code | `assessment = "build"` (project, Ch. 13). `clean_air(raw)` → `(clean, flags, log, report)` for an air-quality table made by a copy of `make_air` in `conftest.py`: formats, duplicates, suspects (spike, stuck sensor, impossible), schema + quarantine, and a missing-data section with both answers; the test checks known injected problems are all caught and the report names both answers | 4 of 37 asserts have no message; add text naming the likely mistake (line-level hints). | Tests pin exact column or index order; accept any order by comparing sets or reindexing, unless order is the point. |

## Counts check

Tiers: drill 1, 3, 4, 6, 8, 9, 11, 15, 19, 21, 24, 25, 31 = 13 ·
applied 2, 5, 7, 10, 12, 16, 20, 22, 23, 26, 32, 33, 34, 35 = 14 ·
deep 13, 14, 17, 27, 28, 29, 36, 37, 38, 39 = 10 · challenge 18, 30, 40 = 3. Total 40.
Kinds: trace 9, 13, 19, 25, 32, 38 = 6 · explain 3, 23, 28, 33 = 4 · code 30.
Assessments: explain p028, trace p032, fix p039, build p040.

## Risks and open questions

- p014: the "hanging" starter must not hang the validator forever: the test's subprocess limit protects it, but the
  starter given to the learner should be a stub (`return False`), not the bad regex. Put the bad regex in `problem.md`.
- p029/p030 margins: pick the effect sizes in the generator so the gap is several standard errors wide; verify 3 seeds.
- pandera changes its failure-case text between versions; tests compare **column names** and row indexes, never the
  `check` text, except in p038 whose expected output must be re-run when pandera is upgraded (say so in `solution.md`).
- p040 is long; keep the generated table to about 45 days × 3 stations so the test stays fast.

## Module summary

- Bare asserts (no message) in 25 problems, mostly 1-2 each; worst: p007, p012, p016, p040, p004, p001, p002, p005.
- Thin test files (3 or fewer tests) in code problems: p014; add edge cases.
- Explain problems (p003, p023, p028, p033) have a model answer but no marking rubric.
- Weak or missing Another way section: none.
- Tests that pin exact column or index order (flexibility risk): p002, p012, p016, p017, p021, p026, p037, p039, p040. All trace problems were re-run and match expected.txt.
