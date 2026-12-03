# Libraries track plan (proposed)

Status: DECIDED (2026-12-03): track `lib`, modules lib.01–lib.08. The entries are PARKED in [libraries-syllabus-entries.yaml](libraries-syllabus-entries.yaml) (not in syllabus.yaml) until the first chapter exists. Nothing written and nothing installed yet; each library is installed when its module starts. Work on `dev`; no commits until Kavya asks.

Goal: a new "Libraries" track for the popular third-party libraries that the other tracks do not cover. Each library is one module, written the same way as the core and DSA modules (chapter plus tested problems), so it works offline once installed.

Covered elsewhere, so NOT in this track: pydantic, httpx, FastAPI, SQLAlchemy, pandas, polars, matplotlib, scikit-learn, PyTorch, pytest, hypothesis, Rich (core), uv, Ruff (core.20, core.25, core.26).

## Proposed track

- Track id: `lib`, title "Libraries" (alternative: `extras`). Modules `lib.01` … `lib.07`.
- Order below is the suggested learning order. Natural language processing is placed early because Kavya rated it as very important.
- 66 problems in total (10 + 6 + 8 + 10 + 10 + 8 + 8 + 6), mixed like the other tracks (about 1/3 drill, 1/3 applied, rest deep and challenge; one each of explain, trace, fix, build).

| Module | Library | What the module teaches | Problems (approx.) |
|---|---|---|---|
| lib.01 | networkx | graphs as data; nodes and edges; BFS, DFS, shortest paths, cycles, topological sort; link to the DSA graph modules | 10 |
| lib.02 | python-dotenv | `.env` files, `load_dotenv`, precedence over real environment variables, keeping secrets out of Git | 6 |
| lib.03 | Pillow | images as pixel data; open, save, resize, crop, rotate, filters; RGB vs RGBA; batch processing | 8 |
| lib.04 | NLTK | tokenising, stop words, stemming and lemmatising, frequency counts, simple text classifiers | 10 |
| lib.05 | spaCy | pipelines, tokens and spans, part-of-speech tags, named entities, rule-based matching | 10 |
| lib.06 | SymPy | symbols and exact arithmetic; simplify, solve, differentiate, integrate; printing results | 8 |
| lib.07 | pygame | event loop, surfaces and drawing, sprites, collisions, frame timing; game logic kept testable | 8 |
| lib.08 | Gradio | turning a Python function into a web page; inputs, outputs, `gr.Interface`; a tiny app | 6 |

## Decisions (answered by Kavya, 2026-12-03)

| # | Question | Recommendation |
|---|---|---|
| D1 | Split NLP into two modules (NLTK, spaCy) or one? | **Two** (decided). |
| D2 | Install the libraries on this machine? | **Install when each module is started**, not now (decided). Install into the project `.venv` with `uv` and record the versions in the chapter as machine-specific values. |
| D3 | Downloads are needed once. Are they acceptable? | Yes, once. Chapters say what to download; the tests then run offline. |
| D4 | Model per module | networkx: Opus, high (many step-by-step graph traces). NLP and SymPy: Opus, high if the traces are tricky; otherwise Sonnet, medium. Others: Sonnet, medium. |

## Rules for every module (from CLAUDE.md)

- One module per session. Do not start the next one unless Kavya asks.
- Chapter: book style, `## N.` sections, `### ` subsections, answers in `<details>` blocks, 6–10 "Visualise it" boxes, Python 3.11 compatible, real run output only, about 20 minutes of total run time.
- Tests are offline and pure Python where possible:
  - networkx: plain graph inputs; no network.
  - Pillow: images made in memory, never files from outside.
  - NLTK and spaCy: tests use rule code and a blank spaCy pipeline (`spacy.blank("en")`) so they do not need the downloaded model. The chapter shows the full-model run as a "Try it" step.
  - SymPy: compare symbolic results with `sympy.simplify(...) == expected`.
  - pygame: game logic (movement, collisions, scoring) is tested as plain functions. Nothing opens a window in tests; the chapter's screenshot or run is labelled as machine-specific. Headless runs use `SDL_VIDEODRIVER=dummy`.
  - Gradio: tests call the handler functions directly; the server is started only in a "Try it" step.
- Every assert has a message that names the likely mistake.
- Each problem has `problem.toml`, `problem.md`, `hints.md` (at least 2 hints), `solution.md`, `mistakes.md`.
- Add the track to `syllabus.yaml` and `config.example.toml` only if it needs settings. Run `./learn validate lib` at the end and report the result.

## Decision 2026-12-03 (later): tutorial modules, no problems

Kavya changed the format of this track: each library module is **one tutorial chapter**: real run output for every example, a controls table (every main function on one page), common traps, and projects. **No `problems/` folder, no graded problems.** `problems: 0` in the syllabus entry; the daily plan skips these modules (nothing to schedule). The problem counts in the table above are therefore **not used**.

Rules for a tutorial module: the chapter rules of CLAUDE.md apply (real output, `## N.` sections, "Visualise it" boxes, Python 3.11 parse); add a "controls on one page" section and 2 or 3 projects with full code and real output; add the library to the `lib` extra in `pyproject.toml`; put the module's syllabus entry (moved out of `libraries-syllabus-entries.yaml`) at the end of the `lib` track in the same session as its chapter.

## Status

- lib.01 networkx: **DONE 2026-12-03** (chapter about 1,780 lines, 56 code blocks run for real, lint clean, three projects: route finder, study planner, who-matters). Library version used: networkx 3.7.
- lib.02 python-dotenv: **DONE 2026-12-03** (chapter about 1,900 lines, 40 code blocks run for real, lint clean, 6 Visualise boxes, three projects: apicheck CLI with a local fake API, envcheck settings doctor, where-does-each-value-come-from report). Library version used: python-dotenv 1.2.4. Found while probing: `${NAME}` is replaced even inside single quotes, and `dotenv run` lets the file win by default (opposite of `load_dotenv`).
- lib.03 Pillow: **DONE 2026-12-03** (chapter about 2,400 lines, 63 code blocks run for real, lint clean, 8 Visualise boxes, three projects: thumbnail + watermark batch tool, contact sheet, picture doctor). Library version used: Pillow 13.0.0. All images are generated by code (seeded `grain()`), nothing to download. Found while probing: JPEG re-saving without edits does not lose more quality (only edits between saves do); `getdata()` is deprecated in Pillow 13; a closed lazy image raises a bare AssertionError.
- lib.04 NLTK: **DONE 2026-12-03** (chapter about 2,000 lines, 53 code blocks run for real, lint clean, 6 Visualise boxes, three projects: topic finder CLI, saved sentiment model, spelling suggester). Library version used: NLTK 3.10.4. Needs the data packages punkt_tab, stopwords, wordnet, averaged_perceptron_tagger_eng, vader_lexicon (downloaded once; `./learn verify lib.04` needs them). Synthetic seeded review data for the classifier; real corpora only as an optional not-run Try it. Found while probing: the leaky feature-selection experiment on random labels scores 0.80 vs 0.525 honest; bigram features made the classifier worse; single-link topic grouping chains topics at low thresholds.
- lib.05 to lib.08: not started (entries parked in [libraries-syllabus-entries.yaml](libraries-syllabus-entries.yaml)).

## Next steps

1. One module per session, in the table order. Model: Sonnet, medium (there are no traces to hand-check any more).
2. Before each module: install the library into the project `.venv` (decided), add it to the `lib` extra, move its entry into `syllabus.yaml`.
