# Problem plan: da.10 EDA, reporting and communication (30 problems)

Rules: [README.md](README.md) (shared, especially R1–R4) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style (`from solution import f`). Ids `da.10.p001`…`p030`, folder `pNNN-slug`.

**Mix:** 10 drill, 10 applied, 7 deep, 3 challenge. **Kinds:** 21 code, 5 trace, 4 explain.
**assessment:** explain = p004, trace = p011, fix = p023, build = p030.
**★ core set (12):** p001, p004, p006, p008, p010, p013, p016, p018, p022, p023, p027, p030.

**Testing notes**
- Data: a **small** FreshBox generator (`make_freshbox`, §2.1, with `n ≤ 1,500` customers) lives in `conftest.py`
  and is passed in as `customers, panel`. Hand-checkable problems use 6–12-row inline tables.
- **Streamlit spiked 2026-11-18** under the runner's limits (pandas + streamlit, tiny app): **2.8 s, 160 MB**.
  What works:
  - `AppTest.from_file("solution.py", default_timeout=30).run()` runs the file **as `__main__`**, so the app layout is
    `def main(df=None): ...` plus `if __name__ == "__main__": main()`. The test can also `import solution` to unit-test the
    logic functions (only a harmless "missing ScriptRunContext" warning is printed).
  - Widgets: `at.multiselect[0].set_value([...]).run()`, `at.selectbox`, `at.slider`, `at.date_input` likewise.
  - Read back: `[m.value for m in at.metric]` (strings, e.g. `'35.0'`), `[m.label for m in at.metric]`,
    `at.title[0].value`, `[m.value for m in at.markdown]`, `[i.value for i in at.info]`, `at.exception` (empty when fine),
    `at.dataframe[0].value` (a DataFrame).
  - **Injecting test data:** `AppTest.from_function(app)` where `app()` does `from solution import main; main(df)`:
    the test's own small DataFrame reaches the app, so the app never reads a file (R1).
- The chapter's `Finding` dataclass, `lint_finding` (§6.4, list of exact issue strings, `VAGUE` phrase list) and
  `render_markdown` are given in `problem.md`/conftest and used as specs. `lint_finding` messages are compared as
  exact strings, so copy them from the chapter.
- `fingerprint(df)` (§7.3) uses `pd.util.hash_pandas_object`; its hex value can change between pandas versions.
  Tests check **properties** (same data → same fingerprint; one changed cell → different; row order matters), never a hash string.
- Matplotlib for p019: `matplotlib.use("Agg")`, inspect the returned figure (see da.09 notes).

## A. From data to decision; the one-page finding (Ch. 1, 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Answer first ✅ | drill | code | `answer_first(question, number, comparison, unit)` → one headline sentence with the number and a comparison word ("from 4.1% to 6.3%"); the chapter's headline checks (number present, comparison word, ≤ 40 words) | Plan names answer_first(...) but problem and tests use headline(...); align the plan, and add a test for a zero or negative before-value and a custom comparison word. | Tests pin one exact sentence; also accept any sentence meeting the chapter checks (number, comparison word, 40 words or fewer), or offer a 'free-form' variant graded by lint. |
| 2 | Actionable or not? ✅ | drill | trace | `⚠ HAND-TRACE` run `lint_finding` on four small `Finding` objects (given code); predict the printed issue lists | Expected output re-run from problem.md and matches; add a finding with a blank-space owner to exercise the not-owner branch. | Exact line match only; let learners first predict just the issue counts (easy level) and then the full lists. |
| 3 | Rewrite the vague finding ✅ | drill | explain | a vague paragraph ("engagement appears to be somewhat down") → rewrite as headline + recommendation + impact range; answer.md: model rewrite + checklist (number, comparison, owner, date, range in business units, limitation) | Self-rated rewrite with a 6-item checklist; add a worked bad-versus-good pair so a learner can see what 'specific' means. | Any rewrite is valid; optional step: paste the rewrite into lint_finding and aim for an empty list. |
| 4 | What makes a finding actionable? ✅ | applied | explain | `assessment = "explain"`; explain to a new analyst why "answer first, with owner, date, range and limitations" is the template (§1.2–1.4). Checklist: decision it changes, who acts, by when, how big (range), how sure, what could make it wrong | Explain with a 6-item checklist (good); add a short 'common weak answer' example so self-rating is less generous. | Free text, any wording; optional harder variant: apply the checklist to a real finding of their own. |

## B. KPIs and metrics (Ch. 3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 5 | Check a KPI definition ✅ | drill | code | `check_kpi(defn)` → list of messages for a KPI definition dict (name, numerator, denominator, grain, owner, direction, type in leading/lagging/vanity/guardrail): missing field, unknown type, a ratio with no denominator; a complete definition → `[]` | Six tests with messages naming mistakes; add a test that message order follows the field order and one for a whitespace-only owner. | Tests compare exact message strings; accepting any message containing the field name would let learners word it their own way. |
| 6 | Monthly KPIs ✅ | applied | code | `monthly_kpis(customers, panel)` (§3.4): active customers, orders per active, churn rate per month; tiny inline data with hand answers; months with no customers → NaN, not 0 | One bare assert (churn_rate_pct for February) has no message; add one naming opening-actives versus closing-actives as the likely mistake. | Works with loops or groupby; tests check columns and index only, so both styles pass; add an optional extra KPI column as a stretch. |
| 7 | A KPI tree that adds up ✅ | applied | code | `revenue_tree(df)` → revenue = active × orders per active × average order value per month; the product equals revenue within 1e-9 for every month (message names the month that fails) | Three bare asserts in the hand example and the multiply-back check; add messages that name which factor (active, orders per active, AOV) is wrong. | Only checks the product equals revenue, so any factor definition passes; add a variant where one month has zero actives (division guard). |
| 8 | Guardrail breaches by hand ✅ | drill | trace | `⚠ HAND-TRACE` the given `guardrail_breaches(kpis, limits)` on a 4-month KPI table with one value exactly on a limit (inclusive rule in the code); predict the printed `(month, kpi, value)` lines | Expected output re-run and matches; the value exactly on the limit is the key case, so also add a month with a missing value. | Line-exact answer only; offer an optional second pass where learners change the limit and predict the new breaches. |

## C. Hypothesis-driven EDA (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 9 | Before and after by hand ✅ | drill | trace | `⚠ HAND-TRACE` given code splits an 8-week churn table at a date (the split week counts as "after") and prints both means `:.2f`; predict them | Expected output re-run and matches; add a split date that falls in a gap week, since the plan says the split week counts as after. | Exact match only; a harder variant could ask for the before/after difference in percentage points as well. |
| 10 | Cut by segment ✅ | applied | code | `segment_table(o, dim)` (§4.4): churn rate before/after per segment, change in points, share of customers; sorted by change; NaN-free | One bare assert (index name is 'channel') pins an implementation detail; give it a message or drop it, and test ties in the sort order. | Tests expect one column order and sorting; accept any order of columns if names match, and add a different segment dimension for a second input shape. |
| 11 | Mix against rate by hand ✅ | deep | trace | `assessment = "trace"`; `⚠ HAND-TRACE` two segments, before/after shares and rates in a 4-row table; the chapter's `mix_rate_decomposition` printed (`:.2f` points): mix, rate, total, and `mix + rate == total` | Expected output re-run and matches; add a line asking which effect (mix or rate) dominates so the answer is interpreted, not only computed. | Exact line match; offer the same table with symmetric weights as a harder follow-up. |
| 12 | Mix–rate decomposition ✅ | deep | code | `mix_rate_decomposition(o, dim)` (§4.5, symmetric weights); the two effects add up to the total within 1e-9; a pure mix change → rate effect 0; a pure rate change → mix effect 0 | One bare assert (rate equals total) lacks a message; the plan fixes symmetric weights, so also test that a different weighting is rejected or labelled. | Tests use hand_example plus property checks, so alternative implementations pass; add a three-segment table as another input shape. |
| 13 | Season and the base year ✅ | applied | code | `yoy_change(series)` compares each month with the same month a year earlier, not the previous month; first year → NaN; a seasonal series with no trend gives ≈ 0 change | Four tests cover trend and labels; add a series with a missing month to show what yoy does with a gap. | Matches by label, so loops, shift or pandas pct_change(12) all pass; add a quarterly series as an extra input shape. |
| 14 | Which hypothesis first? ✅ | drill | explain | given 5 hypotheses for a churn rise, order them by (cheap to test, size of possible effect) and say which data each needs (§4.3) | Explain with a 6-point rubric; the ordering is arguable, so the model answer should state which orderings are also acceptable. | Several valid orders exist; accept any with a stated reason, and add an optional cost-estimate column. |

## D. Testing the hypotheses (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 15 | Rate ratio with an interval ✅ | applied | code | `rate_ratio(e1, n1, e0, n0)` (§5.2) → ratio and 95% CI on the log scale; hand example to 3 decimals; zero events → `ValueError` with a message | One bare range assert (2.5 < lo < rr < hi < 2.9) is too loose to name a mistake; give it a message and test zero events with a stated rule. | Hand example to 3 decimals pins the log-scale method; also accept a continuity-corrected or Wald variant if the statement allowed it. |
| 16 | Holding other things equal ✅ | deep | code | `late_effect(df)` with a logistic model (`smf.logit`) or the chapter's `design()` + statsmodels: the adjusted odds ratio for `late` with CI; on the conftest world (true effect known) the CI contains it; the naive ratio is further away | Tests use random data: check the seed is fixed and add messages explaining that a naive estimate ignores the adjustment variables. | Accepts logit or the chapter's design() path; add a variant with a second confounder as a harder level. |
| 17 | A natural experiment ✅ | deep | code | `price_change_effect(panel, change_date, window_weeks)`: difference-in-differences between affected and unaffected plans; hand data with a known +2 point effect | Good coverage (parallel trends, bad input); add a case with unequal numbers of weeks before and after the change. | Any DiD form (formula or group means) passes; add an optional placebo-date check as a deeper level. |
| 18 | The evidence table ✅ | applied | code | `evidence_table(results)` → DataFrame with hypothesis, estimate, CI, verdict ("supported", "not supported", "inconclusive" by the CI rule); exact labels | Verdict texts are pinned exactly; add a test with a negative estimate and a CI touching zero on both sides to check the direction column. | Exact verdict strings; allow alternative wording via an accepted set, and accept either list or DataFrame input. |
| 19 | A figure for the page ✅ | applied | code | `fig_contributions(summary)` (§6.5): horizontal bars sorted, one bar per cause, title states the largest contributor, x label in points; tested by figure properties | Tests inspect matplotlib objects only; add a check that bars are sorted by absolute size and that long labels are not truncated. | Tests check title, labels and error bars, so any matplotlib styling passes; add an optional version with a colour for the biggest bar. |

## E. Writing and rendering the finding (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 20 | The finding as an object ✅ | drill | code | build a `Finding` from a results dict (`make_finding(R)`, §6.3) so that `lint_finding(f) == []`; the numbers in the text come from `R`, not typed by hand (test changes `R` and expects the text to change) | Tests tie finding text to R (good); add one with a different R to show the numbers change, if not already covered. | Passes as long as lint is clean, so wording is free; add the harder variant of writing the finding without the chapter's template. |
| 21 | Different readers, same numbers ✅ | drill | explain | rewrite one long finding (given) as a 3-sentence message for the CEO and a bullet list for the operations lead, with the **same rounded numbers** (§6.7); answer.md shows both and the checklist: same numbers, decision first, no method detail for the CEO, owner and date for operations | Rewrite with a 5-item checklist; add a word limit (about 3 sentences) to the rubric so the CEO version is checkable. | Free text, any wording; optional extra: a third version for a customer-facing email. |
| 22 | Render the page to HTML ✅ | challenge | code | `render_html(f, source_note)` (§6.6): escapes `<` and `&` in text (`html.escape`), one `<h3>` per section, figures embedded as base64 `<img>` read from `tmp_path` | Good escaping and ordering tests; add a check that user text with a script tag is escaped and that figure paths are not double-escaped. | Tests look for sections in order but allow any HTML markup around them; add an optional CSS or table version as a stretch. |
| 23 | Fix the lying report ✅ | deep | code | `assessment = "fix"`; given a `build_report(R)` that hard-codes two numbers, rounds the CI differently from the estimate and drops limitations when the list is long; fix it. Tests: numbers follow `R`, same rounding rule everywhere, all limitations present, `lint_finding` clean | Five tests name the planted lies; add a test that a second, different R changes the headline again so a patched constant fails. | Any rewrite that computes from R passes; learners may fix by f-string or template; add a fourth planted fault as a harder level. |

## F. Reports as code (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 24 | Re-run for any date ✅ | deep | code | `quick_summary(customers, panel, as_of)` (§7.2) uses only data up to `as_of` (test adds future rows: result must not change, message "future data leaked into the report") | One bare assert on as_of; add a test where as_of falls mid-month to confirm which month is the last complete one. | Plain-type checks allow list or Series results; add the same data with as_of before any data as an edge level. |
| 25 | Provenance fingerprint ✅ | applied | code | `provenance(frames, analysis_date)` → dict of row counts, date range, fingerprints; properties only (same → same, changed cell → different, R3) | Two bare asserts on fingerprints and analysis date; also test that row order does not change the fingerprint if the plan requires it. | Property tests accept any hashing scheme; add an optional different-column-order case. |
| 26 | Check the finished report ✅ | challenge | code | `check_report(md_text, R, figures_dir)` (§7.4) → list of problems: number in text not in `R`, missing figure file, figure referenced but absent, stale date | Three bare list-equality asserts lack messages; they pin exact message text, so a differently worded but correct message fails. | Exact message strings pinned; accept any message that names the number, figure or date, and add a mixed report with all three faults at once. |

## G. Streamlit dashboards and the project (Ch. 8–9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 27 | A first tested app ✅ | drill | code | `solution.py` is a Streamlit app: title, a city multiselect, a revenue `st.metric`; AppTest checks default metric, the value after selecting one city, and the empty-selection message (`st.info`), and that `at.exception` is empty | Streamlit AppTest with a 30 s timeout; add messages naming a missing-widget mistake and keep the app under the spiked 2.8 s. | Tests drive widgets by index, so any layout order must match; allow lookup by label to accept alternative layouts. |
| 28 | Filters as a pure function ✅ | applied | trace | `⚠ HAND-TRACE` the chapter's `filter_data` (§9.2) on an 8-row table with three filter combinations, including an empty list (meaning "no rows", not "all rows"); predict printed row counts | Expected output re-run and matches; add a filter combination that returns no rows to show the empty case. | Exact line match; ask first for the row count per combination as an easier level. |
| 29 | Cache the expensive step ✅ | deep | code | app uses `@st.cache_data` for loading; test counts calls of the loader across two reruns with AppTest (a counter in `st.session_state` or a module global the reference documents) → called once | Two bare asserts (selectbox label and options, metric value) and a call-count design that may be fragile across Streamlit versions; add messages. | Any caching approach that makes one loader call per argument passes; add a variant with ttl to explain cache expiry. |
| 30 | A dashboard with a findings page ✅ | challenge | code | `assessment = "build"`; logic functions (`filter_data`, `monthly_kpis`, `baseline`) + `main(customers, panel)` app with sidebar filters, KPI metrics against the baseline, a chart and a findings tab rendered from `Finding`. Tests: logic unit tests on tiny data; AppTest via `from_function` with test data: default metrics equal the logic's numbers, changing a filter changes them, empty selection shows a message, no exception on a 3×3 smoke grid of filters (keep under 20 s) | Four bare asserts on titles, metrics and warnings pin exact UI text; add messages and accept any title containing the dashboard name. | Logic functions and app are tested separately, so partial credit is possible; add optional extra filters as a stretch. |

## Counts check

Tiers: drill 10 (1, 2, 3, 5, 8, 9, 14, 20, 21, 27) · applied 10 (4, 6, 7, 10, 13, 15, 18, 19, 25, 28) ·
deep 7 (11, 12, 16, 17, 23, 24, 29) · challenge 3 (22, 26, 30) = 30.
Traces 5: 2, 8, 9, 11, 28. Explain 4: 3, 4, 14, 21. Code 21. One assessment of each kind: explain 4, trace 11, fix 23, build 30.

## Risks and open questions

- AppTest timing: the chapter uses `default_timeout=120` for the full dashboard; under the runner budget the
  build test must use small data (n ≤ 1,500) and at most ~9 reruns. Measure the reference: it must finish in ≤ 20 s.
- `st.cache_data` persists across AppTest runs *within one process*; tests that count loader calls must clear it
  (`st.cache_data.clear()`) at the start.
- p16 depends on statsmodels' logit converging on small data; use n ≥ 1,000 and a clear effect.
- Streamlit widget accessors change between versions; the reference pins the ones confirmed above.

## Module summary

- Most common defect: bare asserts with no message, concentrated in p007, p025, p026, p029, p030 (about 18 across 10 problems); fix these first.
- Exact-string pinning of headlines, lint messages and UI text (p001, p018, p026, p030) rejects valid alternative wording.
- p001: the plan names `answer_first` but the tests import `headline`; align the plan.
- All 5 trace problems were re-run and match expected.txt; all 4 explain problems have a checklist rubric; every problem has exactly two hints, so deep and challenge items would gain a third hint.
