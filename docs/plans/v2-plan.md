# Version 2 plan

Status (2026-12-03): step 1 DONE (core.25-core.30 and da.14 written, validated, pushed). Step 2 mostly DONE: swe.11 p011, llm.07 p012 fixed; second-pass fixes validated; plan rows aligned with shipped problems (see v2-mismatch-list.md). Still open: a `./learn validate` run across the whole course, and the no-AI audit (see v2-ideas.md). Work on `dev`; commit and push only when Kavya asks.

Order agreed with Kavya:
1. New chapter: Introduction and working with uv (replaces pip for day-to-day work)
2. Fix the mismatches (plan vs test vs problem text), and finish the validation pass

## Open decisions (answer before step 1 starts)

| # | Question | Recommendation |
|---|---|---|
| D1 | Where does the uv chapter live? Inserting it after core.01 would renumber core.02–core.21 and break the progress DB, plans and cross-links. | New `core.25-working-with-uv` at the end of the core track, with one cross-reference line in core.01 section 6 and core.13 section 13. No renumbering. |
| D2 | uv is not installed on this machine yet. Real command output needs it. | Install uv with the official installer (needs Kavya's OK, it changes the machine). Record `uv --version` in the chapter as a machine-specific value. |
| D3 | What does "version 2" mean: a git branch, a tag, or a label in the changelog? | Keep it on `dev`; add a "v2 changes" list in this file and tag the release later if Kavya wants. |

## Step 0 — model and effort (CLAUDE.md, ask-model-before-core)

- Core module: confirm with Kavya before starting.
- Chapter + problems: Sonnet, medium (normal module).
- Switch to Opus, high only if the lab/test design turns out tricky (not expected).
- Tutor work in `my-work/` stays on Haiku, low.

## Step 1 — uv chapter (`content/core/core.25-working-with-uv/`)

### 1a. Facts to capture by running (not from memory)
Run in a scratch folder under the scratchpad directory, never in `my-work/`:
- `uv --version`, `uv python list`, `uv python install 3.11` (core.01 section 3 already covers uv for Python versions: link, do not repeat)
- `uv init`, `uv add requests` (or a small offline package if the network is blocked), `uv lock`, `uv sync --frozen`, `uv run python -c ...`
- `uv tool run ruff --version` (ruff is used later in core.20)
- The exact files created: `pyproject.toml`, `.python-version`, `uv.lock`, `.venv/`
- Any error text we want students to recognise.
If the network blocks PyPI, say so in the chapter and use only offline commands for the run blocks.

### 1b. Chapter outline (book style, 1,600–2,800 lines, `## N.` sections)
- How to use this chapter
- 1. Why uv: what pip does not give you (speed, lock file, Python versions, one tool for projects)
- 2. Install uv and check it (real output)
- 3. Python versions with `uv python` (short; link to core.01 section 3)
- 4. Starting a project: `uv init`, `pyproject.toml`, `.python-version`
- 5. Dependencies: `uv add`, `uv remove`, dev dependencies, what changes in `pyproject.toml` and `uv.lock`
- 6. Running code: `uv run`, why `.venv` is managed for you and no `activate` is needed
- 7. Locking and syncing: `uv lock`, `uv sync --frozen`, reproducible installs
- 8. Tools without a project: `uvx` / `uv tool run`
- 9. pip to uv translation table (short rows; `pip install` → `uv add` / `uv pip install`, `requirements.txt` → `uv export`)
- 10. Common traps (running the global python, committing `.venv`, hand-editing `uv.lock`, mixing `uv pip` with a project env)
- Summary, Checklist, Further reading

Rules that apply to every new chapter (CLAUDE.md):
- Run only the examples that carry the lesson; paste real output; label machine-specific values (paths, versions).
- Non-runnable teaching blocks are not `python run` blocks.
- Code must parse on Python 3.11.
- 6–10 "Visualise it" prompt boxes, each naming concrete files and values.
- Answers in `<details><summary>Answer</summary>` blocks; no raw HTML otherwise.
- Keep the whole chapter's run time to about 20 minutes (network installs are the risk: keep them to one or two).

### 1c. Problems (10 total; lab convention for real-tool skills)
Proposed mix (about 1/3 drill, 1/3 applied, rest deep/challenge; one each of explain, trace, fix, build):
- Code, offline and testable (tomllib on a `pyproject.toml` string; reading dependency lists; a lock-file reader for a tiny fixed format): 4
- LAB problems (real uv on the learner's machine, explain-kind, checked by a written answer, not a fake test): 2 — e.g. "make a project and show the three files it creates", "break the lock and show the error"
- Explain (why `uv.lock` exists, why `uv run` beats `activate`): 1 — counts as the one explain problem, with a rubric checklist (lab-problems-convention, quality-review rubrics)
- Fix (a broken `pyproject.toml`): 1 — this is the one `fix` problem

Each problem folder: `problem.toml`, `problem.md` (with an example), `hints.md` (at least 2 hints, question → pseudocode), `solution.md`, `mistakes.md`, and `starter.py` / `reference.py` / tests for code problems. Lab problems get template files; `./learn validate` rejects unfilled templates.

### 1d. Wiring
- `syllabus.yaml`: add the chapter's `problems:` count and check the `core` track total.
- `docs/plans/core.25-problem-plan.md` (same format as the other plans).
- Cross-reference lines in core.01 section 6 and core.13 section 13 (small edits, check the rendered text).
- README status and the memory status note.
- Reader check: render the new chapter with `rich.Markdown` directly (not the fallback) and check nothing vanishes.

### 1e. Validation and report
- `./learn validate core.25` — read the tail only.
- `pytest` for the chapter lint and the extracted-file parse (CI job "Python 3.11").
- Report: problem count, kind mix, validation result, which run blocks were real output and which were not run (and why), and the model/effort used.

## Status notes (2026-12-03, evening)

- Rust installed with rustup (rustc 1.100.1, cargo 1.100.1, in `~/.cargo/bin`). New terminals pick it up through the profile line rustup added; if `cargo` is not found, open a new terminal.
- Priority chapters for tomorrow, in this order: **da.14 Polars and Parquet**, then **core.30 Rust for Python developers**. Both are marked priority; the rest follow.
- Standalone Rust and Web (MERN) syllabus, not connected to Python: [v2-syllabus-rust-mern.yaml](v2-syllabus-rust-mern.yaml) (19 modules, 565 problems). Not wired into `syllabus.yaml` (see the rule about modules without chapters).
- Master CI for the 02-12-2026 merge finished green (all jobs).

## Step 1a — priority chapter: da.14 Polars and Parquet (plan written 2026-12-03)

**DONE 2026-12-03:** chapter written (57 code blocks run for real, lint clean), 20/20 problems valid, syllabus entry added, pointer added in da.04. Next: core.30 Rust.

Kavya's priority pick. Plan: [da.14-problem-plan.md](da.14-problem-plan.md) (20 problems, Sonnet medium). Syllabus entry parked in [v2-syllabus-entries.yaml](v2-syllabus-entries.yaml). Placed first among the new chapters, before core.26–core.29; swap the order if you prefer. Polars already has one topic and one problem in da.04 (p054); da.14 goes deep. Other ideas are parked in [v2-ideas.md](v2-ideas.md).

## Step 1a-2 — core.30 Rust for Python developers (plan written 2026-12-03)

**DONE 2026-12-03:** chapter written with real cargo/rustc/maturin output, 15/15 problems valid, syllabus entry added. Next: core.26-core.29.

Kavya's idea: a way from Python towards Rust. Plan: [core.30-problem-plan.md](core.30-problem-plan.md) (15 problems, Sonnet medium). Placed second, right after da.14, before core.26–core.29. Tests model Rust ideas in Python (ownership, borrows, Option/Result, Cargo versions); the real toolchain is chapter output and two labs. **Rust is not installed yet:** the authoring session must ask Kavya before installing it.

## Step 1b — four more core chapters (plans written 2026-12-03)

Chosen by Kavya after the uv chapter. One module per session, each with its own plan file. The existing modules only name these topics; the new chapters teach them hands-on.

| Order | Module | Plan | Problems | Model |
|---|---|---|---|---|
| 1 | core.26 Ruff and pre-commit in practice (**DONE 2026-12-03**) | [core.26-problem-plan.md](core.26-problem-plan.md) | 12 | Sonnet, medium |
| 2 | core.27 Git in depth (**DONE 2026-12-03**) | [core.27-problem-plan.md](core.27-problem-plan.md) | 16 | Opus, high (graph and state tests), then back to Sonnet |
| 3 | core.28 Packaging and publishing (**DONE 2026-12-03**) | [core.28-problem-plan.md](core.28-problem-plan.md) | 13 | Sonnet, medium |
| 4 | core.29 GitHub Actions for Python projects (**DONE 2026-12-03**) | [core.29-problem-plan.md](core.29-problem-plan.md) | 13 | Sonnet, medium |

Limits: Claude never publishes to PyPI or TestPyPI (core.28 has that step as a learner lab). GitHub Actions cannot run locally (core.29 tests model workflows as dicts; the real run is a lab). Syllabus entries for core.26–core.29 are parked in [v2-syllabus-entries.yaml](v2-syllabus-entries.yaml). Add each one to `syllabus.yaml` in the same session as its chapter: a syllabus module without a `chapter.md` fails `test_every_syllabus_module_finds_its_chapter_folder`.

## Step 2 — fix the mismatches

Known items (from docs/plans/quality-review notes, 2026-12-02):
- swe.11 p011: shows two checkbox lists; the task asks for one. Fix the problem text or the test, after checking which side is right against `problem.md`.
- llm.07 p012: key claim marked "general knowledge"; add a source or reword.
- **2026-12-03:** swe.11 p011 fixed (the model answer's rule list is now numbered, so only the rubric uses checkboxes); llm.07 p012 reworded (no unsourced claim); core.04, core.16, da.03 validated clean. The mismatch list is in [v2-mismatch-list.md](v2-mismatch-list.md), plan rows updated 2026-12-03 (23 rows, 12 plan files); lib track entries parked in libraries-syllabus-entries.yaml so the syllabus test passes.
- Plan-vs-test name mismatches: no list was saved. First job of step 2 is to produce the list (compare each `docs/plans/<id>-problem-plan.md` title with its `problem.toml` title and its test names) and show it to Kavya before changing anything.
- Pending validation: the second-pass fixes from 2026-12-02 (core.04 p057, core.16 p007/p008/p027, da.03 p005/p010/p012, the rewritten hints) were never run through `./learn validate`. Run them, read only the failures (`tail`).

Rule: check which side (test or reference) is wrong against the problem statement before changing anything.

Model for step 2: Sonnet, medium. Opus, high only if one of the mismatches needs a trace to be redone.

## Done criteria for version 2

- Chapter `core.25` exists, renders, and validates; the 10 problems pass validation.
- Cross-references added; syllabus and plans updated.
- Mismatch list produced and each item fixed or explicitly parked by Kavya.
- `./learn validate` run across the course; all failures listed and fixed or parked.
- CI green on `dev` before any merge to `master`.
- Nothing committed or pushed until Kavya asks.
