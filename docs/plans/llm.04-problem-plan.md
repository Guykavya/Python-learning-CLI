# Problem plan: llm.04 Evaluating LLM applications (25 problems)

Rules: [README.md](README.md) (shared, read R1–R5 first) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style. Ids `llm.04.p001` … `p025`, folder `pNNN-slug`. Requires llm.03.

**Mix:** 9 drill, 9 applied, 4 deep, 3 challenge. **Kinds:** 18 code, 4 trace, 3 explain.
**assessment:** explain = p008, trace = p003, fix = p021, build = p025.
**★ core set (write first):** p002, p003, p004, p008, p009, p012, p016, p019, p021, p023, p025.

**Testing notes**
- **System under test:** the chapter's compact `RagSystem(docs, cfg=Config())` with `.retrieve(question, pool)` and `.answer(question) -> Result` (Ch. 1.2; BM25 + LSA + RRF + rerank + extractive answerer, no model at all). Copy it verbatim into `conftest.py` when a problem needs a live system; most problems need only **run records** (dicts) written in the test.
- **The judge is simulated:** the chapter's `SimulatedJudge(accuracy, leniency, verbosity_bias, position_bias, seed)` with `.grade(answer, truth) -> str` and `.pairwise(quality_a, quality_b) -> str` goes in `conftest.py`. It is a model of a judge with known biases, not a real model; `problem.md` says so. No real model output anywhere.
- **Statistics:** the solution may use `math` and `random` only (as the chapter). Bootstrap uses an injected `random.Random(seed)`; tests check properties (interval contains the point estimate, narrows with n, paired is narrower than unpaired on correlated data) or recompute with the same seeded `Random`. Sign test and Wilson interval are hand-checked to 4 decimals; `scipy.stats.binomtest` / `proportion_confint`-style values may be used **in the test** as a second opinion (scipy installed).
- Eval cases: `EvalCase(id, question, gold_doc, gold_phrase, kind, tags)` like the chapter; small hand-written sets of 6–12 cases on 3–4 short synthetic documents.

## A. Datasets (Ch. 2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Normalise, exact match, contains ✅ | drill | code | `normalise(text)` (lower, strip punctuation and articles as the chapter), `exact_match(pred, gold)`, `contains_phrase(pred, phrase)`; table of 10 pairs including punctuation, case, numbers `1,000` vs `1000` (statement says: not equal) | 5 bare asserts of 9; the 1,000 versus 1000 rule is in the statement, but it is the main trap and deserves a messaged assert. | Regex or manual tokenising both pass; variant: language-aware stopwords or unit normalisation (2.9 kg vs 2900 g). |
| 2 | Token F1 ✅ | drill | code | `token_f1(pred, gold)` with multiset overlap; both empty → 1.0, one empty → 0.0; repeated words counted once per occurrence; hand-checked | 4 bare asserts; mistakes.md is short (127 chars) and hand-checked fractions are good; add a repeated-word case with message. | Counter or manual counts both pass; variant: weighted F1 or character-level F1. |
| 3 | Trace five metrics on five answers ✅ | drill | trace | `assessment = "trace"`. `⚠ HAND-TRACE` exact match, contains, token F1 (`:.2f`) for 5 answers to one question (the chapter's blind-spot set style: correct but long, wrong but overlapping, negated, number changed, refusal) | Hand-trace verified by running the problem.md code (matches expected.txt); add a note on which line most learners get wrong. Hint overlap is low, which is good. | Learners may compute by hand or by writing the metrics; extension: add a sixth answer to see a new blind spot. |
| 4 | Validate the eval cases ✅ | applied | code | `validate_cases(cases, docs)` → list of problems: duplicate ids, unknown gold doc, gold phrase not in its doc (normalised), unanswerable case with a gold phrase, empty question; each problem names the case id | 9 bare asserts of 13: wrong problem string would not tell which rule failed; add messages naming the rule. | Problem message strings are pinned fully; accept any text containing the case id and a keyword. |
| 5 | Near-duplicate questions ✅ | applied | code | `near_duplicates(cases, threshold=0.8)` by token Jaccard; returns pairs `(id_a, id_b, score)` sorted; `drop_duplicates_of(hand, synthetic)` keeps hand-written cases; hand-checked scores | 5 bare asserts; exact scores like 0.88 pin the tokenisation and rounding, so equivalent normalisation could fail. | Use pytest.approx with the stated tokeniser; variant: use shingles or MinHash for the same output pairs. |
| 6 | A stable dev/test split and a fingerprint ✅ | drill | code | `split_dev_test(cases, test_fraction, salt)` by `sha256(salt + id)` so adding cases never moves old ones; `dataset_hash(cases)` independent of list order, changes when any field changes; tests add cases and check no old case moved | No example and 6 bare asserts; the rule that 0.0 and 1.0 fractions are allowed is only implied, and hash prefix rules may reject valid salt joins. | Any stable hash split passes if old cases do not move; variant: stratified split by tag. |
| 7 | Do two labellers agree? ✅ | drill | code | `cohens_kappa(a, b)`; hand-checked on a 10-label example; perfect agreement → 1.0; the degenerate case where both use one label (expected agreement 1) returns 1.0 if identical (statement rule); unequal lengths → ValueError | 3 bare asserts; check unequal lengths raise and the degenerate rule are stated, and add a three-label case. | Any kappa implementation passes; variant: weighted kappa or Fleiss for three raters. |
| 8 | Why evaluate retrieval separately? ✅ | drill | explain | `assessment = "explain"` (Ch. 3.1): a wrong answer can come from retrieval or generation; fixing the wrong stage wastes work; recall@k is cheap and needs no judge. Checklist: "two stages", "diagnose which failed", "retrieval metrics need only ids", "generation can only use what was retrieved" | Explain with checklist and no example; add a tiny run record where the gold doc is retrieved but the answer is wrong. | Open answer; extension: have the learner list which cheap check would catch each stage. |

## B. Retrieval and answer metrics (Ch. 3–4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 9 | Which stage failed? ✅ | applied | code | `diagnose(case, retrieved_doc_ids, answer_ok, refused)` → `"ok"`, `"retrieval"` (gold doc not retrieved), `"generation"` (retrieved, still wrong), `"false_refusal"`, `"correct_refusal"`, `"false_answer"` (answered an unanswerable case); 8 cases | Only 2 tests (3 asserts, 2 bare); six labels are tested, but precedence between false_refusal and retrieval needs an explicit row. | If-chain or table both pass; variant: add a partial label for a right doc with weak support. |
| 10 | Trace a diagnosis table ✅ | applied | trace | `⚠ HAND-TRACE` the stage counts the chapter's runner prints for 6 given run records, and the slice by `kind` | Hand-trace verified by running the problem.md code (matches expected.txt); add a note on which line most learners get wrong. | Learners may fill the table by hand or write the runner; add a different slice to test generalisation. |
| 11 | Synthetic cases: cheap and dangerous ✅ | drill | explain | Ch. 2.4: why generated questions inflate scores (they copy the document's words), when they are still useful. Checklist: "lexical overlap favours keyword retrieval", "no real user phrasing", "use for coverage, not for the headline number", "dedupe against hand-written" | Explain with checklist, no example; add a concrete generated question next to a real user one so the difference is visible. | Open answer; extension: propose a mix ratio and justify it with the p005 duplicate check. |
| 12 | Measure both sides of refusing ✅ | applied | code | `refusal_rates(records)` → false-answer rate (on unanswerable) and false-refusal rate (on answerable) with their denominators; empty denominators → `None` not 0; hand-checked | 4 bare asserts of 6; None-for-empty-denominator is the important rule, so it needs a named message. | Dict output shape is pinned; accept a dataclass with the same fields; variant: add confidence intervals from p018. |
| 13 | Support score ✅ | applied | code | `support_score(answer, sources)` = share of answer sentences whose content tokens are ≥ 60 % covered by one source (the chapter's rule, stated); a refusal returns 1.0 by statement rule; hand-checked on 4 answers | 4 bare asserts; the 60 percent coverage rule is stated, but sentence-splitting and refusal-detection behaviours are pinned. | Use any sentence splitter that handles the tests; variant: use bigram coverage as a stricter score. |
| 14 | The blind spots of cheap metrics ✅ | deep | explain | Ch. 4.2: for the five answers of p003, say what each metric gets wrong and what catches it instead. Checklist: "negation keeps overlap", "length lowers F1 for correct answers", "numbers need exact checks", "refusal needs its own metric" | Explain with checklist and no example; the five answers come from p003, so a learner skipping p003 lacks context; restate them. | Open answer; extension: add a sixth answer for a hallucinated source and say which check catches it. |

## C. Model-graded evaluation (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 15 | Parse the judge's verdict ✅ | drill | code | `parse_verdict(text)` → `True`, `False` or `None`: accepts `PASS`/`FAIL`, `Verdict: pass`, JSON `{"verdict": "fail"}`; both words present or neither → `None`; never guesses; 12 inputs | 1 bare assert of 8; solid, but add a verdict inside a quoted sentence ('they did not say PASS') to test the never-guess rule. | Regex, JSON-first or token scan all pass; variant: scores 1-5 instead of PASS/FAIL. |
| 16 | Compare the judge with human labels ✅ | applied | code | `agreement_report(human, judge)` → agreement, kappa (reuse p7 logic), abstain rate (judge `None`), false-pass and false-fail counts; abstentions excluded from agreement but reported; hand-checked | No example, 8 bare asserts of 10 (all key counts); the kappa value 0.28/0.48 is pinned from the statement, so a message with the formula would help. | Accept either excluding or counting abstentions as stated; variant: per-category agreement. |
| 17 | Test the judge for position bias ✅ | challenge | code | `position_flip_rate(judge, pairs)` asks `pairwise` in both orders for each pair and counts verdicts that do not swap; `debiased_preference` counts a win only when both orders agree; tests with `SimulatedJudge(position_bias=0.0)` (≈ 0 flips) and `0.3` (clearly more), using fixed seeds and wide margins | No example; 5 bare asserts; SimulatedJudge fixtures cover biased and honest judges, but a random judge (50 percent) is missing. | Any way of calling the judge twice passes; variant: add a third ordering test with ties. |

## D. Statistics for small test sets (Ch. 6–7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 18 | Wilson interval ✅ | drill | code | `wilson_interval(successes, n, z=1.96)`; hand-checked to 4 decimals (and against a second formula in the test); `n = 0` → ValueError; 0/10 and 10/10 stay inside [0, 1] | 1 bare assert; mistakes.md is thin (108 chars) and the second-formula cross-check is good; add z=1.645 case. | Closed form or two-step quadratic both pass; variant: Clopper-Pearson interval with the same tests loosened. |
| 19 | Paired difference: bootstrap and sign test ✅ | deep | code | `paired_difference(new, base, n_boot, seed)` on per-case 0/1 scores keyed by case id (mean diff + bootstrap CI), `sign_test_p(improved, worsened)` exact two-sided binomial with ties dropped; hand-checked p-values (e.g. 8 vs 1 → 0.0391) | No example, 6 bare asserts of 16; bootstrap CI checks bounds only, which is right, but the p-value hand-checks need the formula in the statement. | Any resampling scheme passes with seeded numpy or random; variant: paired t-test for comparison. |
| 20 | Is the change real? ✅ | deep | trace | `⚠ HAND-TRACE` for 4 comparisons (improved/worsened/ties counts given) print the sign-test p (`:.3f`) and the decision at α = 0.05 | Hand-trace verified by running the problem.md code (matches expected.txt); add a note on which line most learners get wrong. | Answer is four p-values and decisions; extension: ask what happens at alpha 0.1 or with one extra improved case. |
| 21 | Fix the comparison ✅ | deep | code | `assessment = "fix"`. Given `compare_runs` with three bugs: compares averages over **different** case sets (must pair by id and report unmatched ids), counts ties as improvements, and uses a one-sided p-value. Each test names one bug | Fix with no example; 4 bare asserts, and the exact p-value 2/... pins the formula, so say that in the statement. | Fix can change code in several ways; tests should accept any correct paired design and unmatched-id report shape. |
| 22 | How many questions do you need? ✅ | applied | trace | `⚠ HAND-TRACE` the chapter's `sample_size_paired(sd, smallest_effect)` for 3 settings (round up), and why halving the effect needs 4× the questions | Hand-trace verified by running the problem.md code (matches expected.txt); add a note on which line most learners get wrong. Hint count is 3, the only trace with a third hint. | Learners can use the formula by hand; extension: ask sample size for a different power target. |

## E. Gates, CI and the project (Ch. 8–9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 23 | A regression gate ✅ | challenge | code | `gate(base, new, rules)`: per-metric maximum allowed drop, minimum absolute levels, cost/latency ceilings, an `accepted` list of trade-offs that turns a named failure into a warning; returns `{"passed", "failures", "warnings"}` with readable reasons; refuses to compare runs whose dataset hashes differ | No example, 5 bare asserts; failure strings like 'latency_ms = 250.000 is above' are pinned character for character. | Check that failure strings contain the metric name instead of equality; variant: add per-tag rules. |
| 24 | Run, slice, save and load ✅ | applied | code | `run_eval(system, cases)` → run dict with per-case records, dataset hash, config and label; `summarize(run, tag=None)` slices by tag; `save_run`/`load_run` JSON round-trip in `tmp_path`; uses the conftest `RagSystem` on 8 cases | No example, 8 bare asserts of 17 on run dict keys; set(row) equality pins exact keys, which rejects richer records. | Allow supersets of keys; variant: stream results to a JSONL file as the run goes. |
| 25 | An evaluation suite with a CI gate ✅ | challenge | code | `assessment = "build"`: `main(argv)` with `baseline` (writes a run) and `check` (runs, compares with the saved baseline, prints a report, exit 0/1). Tests: unchanged system passes; a config change that breaks retrieval (pool=1) fails with a reason naming recall; an accepted trade-off passes with a warning | No example, 5 bare asserts; the printed report starts with an exact string and a subprocess-style main call may be fragile on exit codes. | Test the exit code and key numbers, not report layout; variant: add a --update-baseline command. |

## Counts check

Tiers: drill 1, 2, 3, 6, 7, 8, 11, 15, 18 (9); applied 4, 5, 9, 10, 12, 13, 16, 22, 24 (9); deep 14, 19, 20, 21 (4); challenge 17, 23, 25 (3). Total 25.
Kinds: trace 3, 10, 20, 22 (4); explain 8, 11, 14 (3); code 18.
One assessment of each kind: explain p008, trace p003, fix p021, build p025.

## Risks and open questions

- The metrics' exact rules (article removal, punctuation, sentence split, support threshold) must be copied from the chapter into `problem.md`; hand-checked numbers depend on them.
- p017: the simulated judge is random; choose seeds and pair counts so the reference passes on 3 seeds with a wide margin (README R3).
- p019: bootstrap intervals are random; test properties or recompute with the same seeded `Random` in the test. Do not hard-code bootstrap bounds.
- p024/p025 run the conftest `RagSystem` (BM25 + LSA in NumPy): keep the corpus to ≤ 4 documents so the test stays under a few seconds.


## Decisions while writing (2026-11-27)

- The chapter's modules (kestrel_docs, ragsys, evalset, stats, evalmetrics, runner, judge) are extracted verbatim from `chapter.md`; where the chapter and this plan disagree the chapter wins: p001 `normalise` does not strip articles and `1,000` is not `1000`; p002 returns 1.0 for two empty answers (the chapter returns 0.0; the plan's rule is used and stated); p013 is the chapter's `support_score` (word-level, zero on an invented number), not a sentence-level rule, and a refusal scores 0.0 as in the chapter table; p015 `parse_verdict` also accepts pass/fail words (the chapter reads only JSON `correct`/`incorrect`).
- p003 and p014 use the chapter's five answers (A to E) and reproduce its table (1.00, 0.36, 0.93, 0.35, 0.09).
- p017: the plan's "equal-quality pairs give about 0 flips with no bias" is wrong (equal answers flip half the time); the problem has `first_position_rate` (equal answers, share of "A"), `position_flip_rate` (different qualities, two orders) and `debiased_preference`. Statistical tests use fixed seeds and wide margins.
- p019 `paired_difference` takes dicts by case id and reports unmatched ids; p021's three bugs are different case sets, ties counted as improvements and a one-sided p-value.
- p022 uses sd 0.45/0.30 so no value lands exactly on an integer before `ceil` (float safety); the "4x" ratio is 636/159.
- p023 `gate` works on summary dicts (`max_drop`, `min_level`, `max_value`, `accepted`); the per-case statistical gate is the chapter's `gate` inside p025's given code.
- p024 runs the chapter's `RagSystem` on 10 of the Kestrel cases; p025 is `main(argv, factory, docs)` with the chapter's library given in `starter.py`; its tests use the 44 hand-written Kestrel cases (baseline ok 0.61, retrieval_hit 0.81, false_answer 0.25, wrong_refusal 0.36, measured); the accepted trade-off case uses `min_coverage` 0.6 with `--accept ok,wrong_refusal`.

## Module summary

- Highest bare-assert density in the track: 04.4 (9), 04.16 (8), 04.24 (8), 04.6 (6), 04.19 (6), 04.1, 04.5, 04.17, 04.23, 04.25 (5 each); fix these first.
- Exact-string pins reject valid wording: 04.4 problem strings, 04.23 failure strings, 04.24 set(row) key equality, 04.25 printed report.
- mistakes.md is thin in 04.2 (127 chars), 04.18 (108 chars): expand with the real traps.
- Hand-traces 04.3, 04.10, 04.20, 04.22 verified by running (match); explain problems 04.8, 04.11, 04.14 have rubrics but no weak-answer sample.
- 04.9 has only 2 tests; add precedence rows (false_refusal versus retrieval).
