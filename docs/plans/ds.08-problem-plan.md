# Problem plan: ds.08 Other special data: text and recommenders (30 problems)

Rules: [README.md](README.md) (shared rules, R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style (`from solution import f`). Ids `ds.08.p001` … `p030`, folder `pNNN-slug`. Requires ds.05. Libraries: NumPy, pandas,
SciPy (sparse), scikit-learn. **NLTK, spaCy, gensim, Surprise are not installed**; no corpus downloads.

**Mix:** 10 drill, 10 applied, 7 deep, 3 challenge. **Kinds:** 21 code, 6 trace, 3 explain.
**assessment:** explain = p014, trace = p006, fix = p012, build = p030.
**★ core set (write first, 12):** 1, 4, 6, 7, 10, 12, 14, 18, 20, 23, 26, 30. Outcome (TF-IDF classifier and explain its errors):
p10–p15.

**Testing notes**
- Data: the chapter's generators in `conftest.py`: `make_tickets(n, seed, agent_shortcut)` and `make_reviews(n, seed)` (synthetic
  support tickets and reviews with typos, negation and a planted shortcut), `make_ratings(n_users, n_items, seed)` (ratings from hidden
  tastes). Small sizes: ≤ 1,200 documents, ≤ 300 users × 150 items, so every file stays ≤ ~15 s.
- From-scratch text features match scikit-learn **exactly** (`CountVectorizer(token_pattern=..., lowercase=True)` with the same tokeniser,
  `TfidfTransformer(smooth_idf=True, sublinear_tf=...)`, L2 norm) — compare dense arrays with `atol=1e-12` and vocabularies as dicts.
- Recommenders are checked against **slow obvious versions** (nested loops over a tiny matrix) and against properties (no already-seen
  items recommended, top-N length, metrics in [0, 1]); matrix factorisation by loss decrease and by beating the bias model on held-out
  RMSE on 2 seeds (margins measured by the author), never by fixed numbers (R3).
- Evaluation split is per user, by time: `split_leave_last(df, k)`; the test checks no user's test rating is earlier than their train ratings.

## A. Text to tokens to vectors (Ch. 1–3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Tokenise ✅ | drill | code | `tokenize(text)` lower-cases and keeps `[a-z0-9']+` tokens, as §2.1; punctuation, digits, apostrophes, empty string | No test that inputs are left unmodified. | Add an optional harder variant of `tokenize` (larger input, NaN values or Series input) and keep a loop-based and a vectorised route both passing. |
| 2 | A crude stemmer ✅ | drill | trace | `⚠ HAND-TRACE` given `crude_stem` (the chapter suffix list, §2.2), print the stem of 8 words (`running`, `studies`, `cats`, `is`, `happily` …); the solution shows two words the stemmer merges wrongly Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 3 | Word and character n-grams ✅ | drill | trace | `⚠ HAND-TRACE` print the word bigrams of `"not good at all"` and the character 3-grams (with `analyzer="char_wb"` boundary spaces) of `"cat"` | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 4 | Bag of words from scratch ✅ | applied | code | `bow_scratch(docs)` returns `(vocab, sparse count matrix)`; equals `CountVectorizer` with the same token pattern (vocab and matrix) | 1 of 9 asserts have no message (line 82: `X.shape == (2, len(vocab)) and list(s) =`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 5 | Zipf's law, measured ✅ | deep | code | `zipf_slope(docs)` fits log(frequency) on log(rank) for the top 200 words; slope between −1.3 and −0.7 on the reviews; a uniform random text gives a flatter slope | No edge-case input (empty, single row, ties, constant column) is tested; no test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |

## B. TF-IDF and search (Ch. 4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 6 | Trace TF-IDF by hand ✅ | drill | trace | `assessment = "trace"`; `⚠ HAND-TRACE` three 3-word documents: print the smoothed idf of each word and the L2-normalised tf-idf row of document 1, to 3 decimals | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 7 | TF-IDF from scratch ✅ | applied | code | `tfidf_scratch(count_matrix, smooth, sublinear)`; equals `TfidfTransformer` for all four switch combinations | 1 of 8 asserts have no message (line 81: `not np.isnan(T.toarray()).any()`), so a failure names no mistake. | Parity tolerance 1e-12 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions. |
| 8 | Cosine search ✅ | applied | code | `search(query, docs, k)` returns the top-k document indices by cosine similarity of TF-IDF vectors; an exact duplicate ranks first; query words not in the vocabulary are ignored | No test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 9 | Sparse memory ✅ | applied | explain | why the TF-IDF matrix must stay sparse: estimate the dense size of 100,000 documents × 50,000 words in float64 against a CSR matrix with 60 non-zeros per row (worked numbers), and name the operations that silently densify (`.toarray()`, centring, `StandardScaler()` without `with_mean=False`); checklist Answer.md checklist has 6 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |

## C. A text classifier and its errors (Ch. 5–6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 10 | Baseline first, then TF-IDF + linear model ✅ | applied | code | `ticket_classifier()` returns a pipeline (`TfidfVectorizer` + `LogisticRegression`); CV macro-F1 beats `DummyClassifier` by a clear margin | 3 of 7 asserts have no message (line 74: `list(pipe.classes_) == ["billing", "bug"`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 11 | Tune text step and model together ✅ | applied | code | `tune_text(X, y)` with a grid over `ngram_range` and `C` (≤ 8 candidates, 3 folds); best pipeline refits | 4 of 9 asserts have no message (line 69: `gs.n_splits_ == 3 and gs.scoring == "acc`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 12 | Fix the shortcut classifier ✅ | applied | code | `assessment = "fix"`; given a classifier trained on tickets whose agent signature leaks the label (`agent_shortcut=True`); fix: `strip_signature` inside the pipeline; tests: accuracy on a test set **without** the signature recovers (band), and the top words no longer contain agent names | No edge-case input (empty, single row, ties, constant column) is tested. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 13 | Top words per class ✅ | drill | code | `top_words(pipe, k)` reads the coefficients with feature names; returns a dict class → k words; the planted keywords appear | 2 of 7 asserts have no message (line 107: `set(out) == {0, 1}`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |
| 14 | Explain the classifier's mistakes ✅ | deep | explain | `assessment = "explain"`; the outcome: from a printed confusion matrix, a list of 6 mistakes and `explain(pipe, text)` output (in `problem.md`), explain the two main error causes (negation, typos/unknown words) and what you would change; checklist | Answer.md checklist has 7 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |
| 15 | Explain one prediction exactly ✅ | deep | code | `explain(pipe, text, k)` returns the k words with the largest contribution (tf-idf × coefficient) to the predicted class; contributions + intercept equal the decision function (exact) | 4 of 11 asserts have no message (line 112: `e["predicted"] == review_model.predict([`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 16 | Negation ✅ | challenge | code | `negation_features(text)` marks words after "not"/"never" until punctuation (`not_good`); with it, accuracy on negated reviews improves over plain unigrams (re-measured with the same folds) | 1 of 11 asserts have no message (line 59: `acc(marked, ~has_not) >= acc(plain, ~has`), so a failure names no mistake; no test that inputs are left unmodified. | Seeded data pins one stream; assert statistical bands so any valid sampler or ordering passes. |

## D. Beyond bag of words (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 17 | Hashing trick ✅ | drill | trace | `⚠ HAND-TRACE` given a fixed toy hash (sum of character codes mod 8, inline), print the bucket of 6 words and which ones collide | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 18 | Latent semantic analysis ✅ | deep | code | `lsa(X, k, seed)` with `TruncatedSVD`; two documents that share no word but share topic words' neighbours become more similar in LSA space than in TF-IDF space | No test that inputs are left unmodified. | Parity tolerance 1e-09 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions. |

## E. Recommenders: data, split, metrics (Ch. 8–9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 19 | Split by time per user ✅ | drill | code | `split_leave_last(df, k)` holds out each user's last k ratings by timestamp; users with ≤ k ratings stay in train | 1 of 10 asserts have no message (line 59: `list(train.columns) == list(df.columns) `), so a failure names no mistake. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 20 | Precision, recall and NDCG at k ✅ | drill | code | `user_metrics(rec, relevant, k)` with `dcg`; perfect ranking → NDCG 1; inline hand-computed cases | 3 of 11 asserts have no message (line 10: `abs(dcg([0, 1]) - 1 / math.log2(3)) < 1e`), so a failure names no mistake; no test that inputs are left unmodified. | Exact float equality on some values; use approx comparisons. |
| 21 | Trace NDCG ✅ | drill | trace | `⚠ HAND-TRACE` hits `[1, 0, 1, 0, 0]` with 2 relevant items: print DCG, ideal DCG and NDCG to 3 decimals | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |
| 22 | Offline evaluation is biased ✅ | applied | explain | why held-out ratings over-reward popular items (missing not at random) and what an evaluation can do about it; checklist | Answer.md checklist has 6 items but the statement shows no example of a good answer length or shape; solution.md has no another-way note. | Self-graded against the checklist, so any wording works; add an optional audience variant (manager versus analyst) and a hint that lists the concepts to cover. |

## F. Baselines, neighbours, factorisation (Ch. 10–12)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 23 | Popularity top-N ✅ | drill | code | `Popularity().fit(train).recommend(users, k)` never returns already-seen items; ties broken by item id | 1 of 6 asserts have no message (line 47: `recs.shape == (n_users, 10) and np.issub`), so a failure names no mistake; no test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 24 | The bias model ✅ | applied | code | `BiasModel(reg)` with global mean + shrunk user and item biases (`shrunk_mean(C)`); RMSE beats the global mean on the test split | No test that inputs are left unmodified. | Parity tolerance 1e-10 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions; isinstance or type checks may pin the return type; accept array-likes via np.asarray. |
| 25 | Item-kNN with shrinkage ✅ | applied | code | `ItemKNN(k, shrinkage)` with cosine item similarities shrunk by `n/(n + shrinkage)`; equals a slow loop implementation on a 6×5 matrix; no seen items recommended | 1 of 6 asserts have no message (line 100: `recs.shape == (60, 5)`), so a failure names no mistake; no test that inputs are left unmodified. | Parity tolerance 1e-12 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions; isinstance or type checks may pin the return type; accept array-likes via np.asarray. |
| 26 | Matrix factorisation by SGD ✅ | deep | code | `MF_SGD(k, lr, reg, epochs, seed)` on residuals of the bias model; training loss decreases every epoch; held-out RMSE beats the bias model on 2 seeds | 1 of 6 asserts have no message (line 80: `S.shape == (300, 150)`), so a failure names no mistake; no test that inputs are left unmodified. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |
| 27 | ALS in closed form ✅ | challenge | code | `als_fit(df, base, k, lam, iters, seed)`; each half-step solves ridge problems exactly (check one user vector against `np.linalg.solve`); loss never increases | No test that inputs are left unmodified. | Parity tolerance 1e-09 against the library rejects numerically different but valid routes (solver, summation order); loosen to about 1e-6 or compare predictions; isinstance or type checks may pin the return type; accept array-likes via np.asarray. |
| 28 | Cold start and popularity bias ✅ | deep | trace | `⚠ HAND-TRACE` given recommendation lists for 4 users (inline), print catalogue coverage and the `gini` of item exposure, to 3 decimals | Hand-trace verified (running the code reproduces expected.txt); solution.md has no another-way note (e.g. a shortcut check). | Accepts only the exact printed text; allow whitespace/rounding-insensitive matching and add an optional follow-up edit-the-input-and-predict variant; add a third hint that traces the first line. |

## G. Project (Ch. 13–14)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 29 | Implicit feedback evaluation ✅ | deep | code | `hit_rate_at_k(scores, test, k)` for implicit data and `cold_hit_rate` (§13.2) for users with ≤ 3 train items; checked on tiny inline matrices | 2 of 12 asserts have no message (line 27: `hit_rate_at_k(SCORES, SEEN, {1: {5}}, 6)`), so a failure names no mistake; no test that inputs are left unmodified. | Exact float equality on some values; use approx comparisons. |
| 30 | The movie recommender library ✅ | challenge | code | `assessment = "build"`; the §14 library: `Popularity`, `BiasModel`, `ItemKNN`, `BiasMF` with a shared `fit/recommend/predict` interface plus `evaluate(models, train, test, k)` returning a table of RMSE, precision@k, NDCG@k and coverage; tests: interface, no seen items, the ordering bias < popularity on RMSE, MF ≥ bias on NDCG on 2 seeds | 3 of 19 asserts have no message (line 84: `list(table.index) == ["popularity", "bia`), so a failure names no mistake; no edge-case input (empty, single row, ties, constant column) is tested. | isinstance or type checks may pin the return type; confirm they only test what the statement promises and accept array-likes via np.asarray. |

## Module summary

- Review of 30 problems, done by static scan (AST of tests, file structure, trace outputs re-run) plus a skim of selected problems; not every problem was read in full.
- Bare asserts (no message) are the most common test defect: 14 code problems have some; fix first (most bare asserts): p015(4), p011(4), p030(3), p020(3), p010(3), p029(2).
- Hints without any pseudocode step in 9 problems (e.g. p002, p003, p006, p009, p014, p017); solution.md lacks an another-way note in 9 and a cost statement in 6.


## Counts check

Tiers: drill 10 (1, 2, 3, 6, 13, 17, 19, 20, 21, 23), applied 10 (4, 7, 8, 9, 10, 11, 12, 22, 24, 25),
deep 7 (5, 14, 15, 18, 26, 28, 29), challenge 3 (16, 27, 30).
Kinds: trace 6 (2, 3, 6, 17, 21, 28), explain 3 (9, 14, 22), code 21.
Assessment: explain p014, trace p006, fix p012, build p030 — exactly one each.

## Risks and open questions

- `CountVectorizer`'s default token pattern drops 1-character tokens; p004's `problem.md` must give the exact pattern used by both sides.
- `make_tickets(agent_shortcut=...)` signature: copy from the chapter (§1.3) exactly; p012 depends on it.
- MF results vary with seeds; margins in p026/p030 must be measured on the reference with 3 seeds.

## Decisions while writing (2026-11-27)

- p001/p004: the tokeniser is the chapter's actual one, `(?u)\b\w\w+\b` on lower-cased text (the plan said `[a-z0-9']+`, which would not match `CountVectorizer`). `bow_scratch` returns `(vocab, X)` as in the plan.
- p005: the plan's expected slope on the chapter's reviews (-1.3 to -0.7) is impossible: the reviews have only 38 distinct words (measured slope -0.53, tickets -1.50). The test uses a synthetic Zipf corpus (measured -0.99) and a uniform one (-0.06).
- p016: the reviews have no punctuation, so "until punctuation" would mark every word after `not`; `negation_features(text, scope=1)` marks the next `scope` words (stopping at punctuation). Negated-slice accuracy 0.359 -> 0.967 (measured).
- p012: signature `train_classifier(texts, labels)` + `strip_signature(text)`; 2,400 development tickets as in the chapter (clean 0.935, shortcut 0.882 on the new period; at 1,200 rows the gap shrinks to 0.931 vs 0.893).
- Recommender models use the chapter library's interface `fit(train, n_users, n_items)` (the plan's `Popularity().fit(train)` cannot know the catalogue size). p025's `ItemKNN.fit` also takes a `base` model (R1: helpers as arguments); in p030 it builds its own `BiasModel`.
- p019: users with `k` or fewer ratings stay entirely in train (the chapter's version would put them all in test).
- p026: the factorisation learns its own biases (chapter 12.2) instead of working on the residuals of a bias model; p027 (ALS) does use residuals of a given base model.
- Recommender tests use 300 users x 150-200 items; the chapter's `make_ratings` needs at least 24 items (it plants 24 late releases). `recommend` assumes every user has at least `k` unrated items, so tests use a 200-item catalogue where that always holds (activity is capped at 150).
- p030 orderings at 300 x 200: the bias model beats popularity on RMSE and MF >= bias on NDCG on both seeds; unlike the chapter's 600 x 300 data the bias model also beats popularity on NDCG at this size, so the test does not assert the chapter's NDCG ordering of those two.
- p020/p021: NDCG@k hand cases from the chapter (0.7039) and a 2-relevant case (DCG 1.500, ideal 1.631, NDCG 0.920).
