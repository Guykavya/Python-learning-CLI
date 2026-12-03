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

## Next steps

1. Write `lib.01` networkx (chapter plus problems) on Opus, high effort; install networkx first (with Kavya's OK) and capture its version.
2. Validate and report. Then the next module, one per session, in the order above.
3. Syllabus entries are done; `./learn syllabus lib` shows all eight modules.
