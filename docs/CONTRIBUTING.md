# How to contribute to the Python CLI Learning Module

The Python CLI Learning Module is created and maintained by Kavya Baghel, who owns the project
and reviews every pull request. Thank you for helping. This project is open source: the program is MIT, the course
material is Creative Commons BY-NC-SA 4.0 (see [Licence of your contribution](#licence-of-your-contribution)).
Fixes to a typo, a wrong test, or a confusing explanation are as welcome as whole new problems.

## Requirements

- Git
- Python 3.11 or newer (3.11 is the oldest supported version; CI runs it)
- A GitHub account

## Step 1: Fork the repository

Click **Fork** on the project's GitHub page. Work in your fork, never directly in the original.

## Step 2: Clone and set up

```bash
git clone https://github.com/<your-username>/python-cli-learning-module.git
cd python-cli-learning-module
git checkout dev
./learn init          # Windows: learn.cmd init
pip install -e ".[tui]" pytest   # only for engine work: tests and the full-screen mode
```

Heavy packages are optional extras (`pip install -e ".[ml]"`). Install them only for the
module you are working on.

## Branches

- `master` is the stable public course. **Do not open pull requests against it.**
- `dev` is where modules and fixes are written. **Open your pull request against `dev`.**
- Create your own branch from `dev`, named for the change, for example
  `fix/core-05-p012-test` or `feature/dsa-18-problems`.

## Project structure

| Path | What lives there | Where new work goes |
|---|---|---|
| `content/<track>/<id>-<slug>/chapter.md` | The chapter (book-style text) | Edit existing chapters for fixes |
| `content/<track>/<id>-<slug>/problems/` | One folder per problem | New problems via `learn new` |
| `syllabus.yaml` | Tracks, modules, topics, problem counts | Only when a module is added or changed |
| `engine/learn/` | The CLI engine (MIT) | Bug fixes and features |
| `engine/tests/` | Tests of the engine | Every engine change needs one |
| `docs/guides/` | Authoring and study guides | Keep in step with the code |
| `docs/plans/` | Problem plans per module | Tick items you finish |

Personal files (`my-work/`, `data/`, `config.toml`, `playground/`, `library/`) are gitignored.
Never add them to a pull request.

## Types of contribution

1. **Report a mistake.** Open an issue with the problem id (for example `core.04.p058`), what
   you ran, what you expected, and what you got. A wrong expected output is the most common bug.
2. **Fix content.** Typos, unclear wording, a test whose message teaches the wrong thing.
3. **Add problems.** Follow [`docs/guides/authoring.md`](guides/authoring.md).
4. **Add or rewrite a module.** Open an issue first so two people do not write the same one.
5. **Improve the engine.** Bug fixes, platform fixes (Windows, macOS), accessibility, speed.

## Writing problems

Start with `learn new <module-id> "Title" --tier applied --kind code`, then edit the files.
The full rules are in [`docs/guides/authoring.md`](guides/authoring.md); the ones that
matter most:

- Every problem has `problem.toml`, `problem.md` (with an example), `hints.md` (at least two,
  from a guiding question to pseudocode), `solution.md` and `mistakes.md`.
- **Tests teach.** Every `assert` has a message naming the likely mistake.
- Use only Python features taught in that module or earlier ones.
- **Hand-trace** any test that walks through steps (grids, turns, loops) and check the
  expected output yourself. A wrong trace is the classic bug.
- `starter.py` must **fail** the tests and `reference.py` must **pass** them. `learn validate` checks both.
- A starter must never loop over, or call `list()` on, an input a test makes infinite.

## Writing or editing chapters

- Simple, clear English. Explain the "why" before the "how".
- Main sections are `## N. Title`, subsections `### `. Standard Markdown only (the terminal
  reader renders it with `rich`); the only HTML allowed is `<details><summary>` answer boxes.
- Example output must come from really running the code. Never invent numbers.
- Chapter code must parse on Python 3.11: no backslash and no same-type quote inside `{...}` of an f-string.

## Check your work before opening a pull request

```bash
./learn validate <module-id>     # content changes: lists only the failures
pytest                           # engine changes (runs the tests in engine/tests)
```

Do not open a pull request while validation or the tests fail. If a problem fails, work out
whether the tests or the reference are wrong by checking against the problem statement
before changing anything.

## Pushing your changes and opening a pull request

1. Commit with a short, descriptive message, for example `core.05: fix expected output of p012`.
2. Push the branch to your fork:
   ```bash
   git push -u origin <your-branch>
   ```
3. On GitHub, open a pull request from your branch to **`dev`** of the original repository.
4. Start the title with a prefix: `Feature:`, `Fix:`, `Content:`, `Docs:`, `Refactor:` or `Test:`.
5. In the description say what changed, which modules or problems it touches, and how you checked it
   (the `learn validate` result or the `pytest` result).
6. Review comments are answered by pushing more commits to the same branch.

Keep one pull request to one topic. A small pull request is reviewed faster.

## Coding style (engine)

- Follow PEP 8 and match the style of the file you are editing.
- Add new settings to `config.example.toml` too, with an empty personal value.
- Scoring, hints, plans and review rules live in `engine/learn/cli.py` only, never in a screen,
  so plain mode and full-screen mode always agree.
- The full-screen mode (Textual) is an optional extra and must never become a base dependency.
  Pipes, scripts and CI must never start a full-screen app.
- Every new screen needs a headless test in `engine/tests`.
- The course must keep working fully offline, with no AI and no network. Do not add
  features that need an online service.

## Licence of your contribution

By opening a pull request you agree that your contribution is released under the licence of
the part you change, and that you have the right to share it:

- `engine/`, launchers, `pyproject.toml`, `.github/`: [MIT](../LICENSE)
- `content/`, `syllabus.yaml`, `docs/`, `README.md`: [CC BY-NC-SA 4.0](../LICENSE-CONTENT)

Do not copy text, problems or tests from books, courses, or other repositories unless their
licence allows it. Write them in your own words.

## Additional notes

- Be kind and patient. Many contributors are students.
- Questions are welcome in an issue; there are no silly ones.
