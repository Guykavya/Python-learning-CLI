# Writing your own problems

The module keeps growing without any AI if you add problems yourself.
Writing a good problem with tests is itself one of the best ways to learn a topic.

## Create one

```bash
learn new core.05 "Remove duplicates keeping order" --tier applied --kind code
```

This creates `content/core/<module folder>/problems/pNNN-<slug>/` with every file filled
with a template. Edit them, then run:

```bash
learn validate core.05
```

Validation checks that every file exists, that there are at least two hints,
that `reference.py` passes the tests, and that `starter.py` does **not** pass them.

## The three kinds

| Kind | You write | The learner writes | Checked by |
|---|---|---|---|
| `code` | `starter.py`, `test_solution.py`, `reference.py` | `solution.py` | pytest |
| `trace` | the code inside `problem.md`, and `expected.txt` | `answer.txt` | exact line-by-line match |
| `explain` | `answer.md` (model answer) | `answer.md` | self-rating against the model answer |

## Files in every problem

- `problem.toml` holds the id, title, tier, kind, topics, and optional `difficulty`, `minutes` and `assessment`.
- `problem.md` holds the statement, with at least one example.
- `hints.md` holds sections `## Hint 1`, `## Hint 2`, and so on. Go from a guiding question to pseudocode.
- `solution.md` holds the walkthrough: approach, code, complexity, another way.
- `mistakes.md` holds the common mistakes and why they are wrong.

## The rubric at the end of every explain `answer.md`

The learner rates their own explanation 1/2/3 against `answer.md`. So that the rating is honest, the model
answer always ends with this block, and nothing after it:

```
**Checklist: your answer should mention**
- [ ] ★ <the core idea the problem exists to teach>
- [ ] <a supporting point>
- [ ] <a supporting point>
- [ ] <a supporting point>

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
```

- 4 to 7 points, each one short, concrete line (name the idea, term or verdict; never "explains it well").
- Mark 1 or 2 points with `★` (3 only when the task has three separate questions that are each the point).
  An answer without a ★ point has "missed key ideas".
- Every point must appear in the model answer above it. Labs use the same block after their self-check list.

## Tiers

| Tier | Meaning |
|---|---|
| `drill` | Exercises one concept in isolation |
| `applied` | A realistic small task using the concept |
| `deep` | Explain, debug, trace or compare. Edge cases and internals |
| `challenge` | An unfamiliar combination with earlier topics |

Set `assessment = "explain" | "trace" | "fix" | "build"` on the problems that prove mastery.
Each module should have one of each.

## Writing tests that teach

Every assertion should carry a message that explains the likely mistake, for example:

```python
assert run("0\n") == ["0"], "0 has one digit, 0. Make sure your loop does not print nothing."
```

**Two test styles:**

- **Function style**, from core.06 onward. The test imports from `solution`:
  `from solution import dedupe`.
- **Script style**, for early modules before functions. The test runs `solution.py` as a
  program, feeds keyboard input, and checks printed lines. Copy the `run()` helper from
  any core.02 problem.

Data files the tests need go in a `fixtures/` folder inside the problem.

## Library tracks (swe, da, ds, ml, llm) and larger batches

Problems that use pandas, scikit-learn, torch, web frameworks or LLM fakes have extra rules (what the runner copies,
the 60 s / 1 GiB limits, seeds, version traps). Read these first:

- [problem-writing-library-tracks.md](problem-writing-library-tracks.md): the loop, skeletons and the pre-tick checklist
- [fixtures-and-data.md](fixtures-and-data.md): where a problem's data comes from
- [validation-triage.md](validation-triage.md): what to do when `learn validate` fails
- [../plans/README.md](../plans/README.md): rules R1-R5, status table, and the plan for every unwritten module
- Capstones: `capstone-<track>.md` in this folder

## Lab problems: things a test cannot run

Some skills need a real outside program: Postgres, Redis, Docker, Nginx, Excel, Power BI, a browser,
cron, GitHub Actions, a real LLM. A test must never run them (see R2 in `docs/plans/README.md`), and a
fake would teach the wrong thing. For the real hands-on step, write a **lab problem**. It is a normal
`kind = "explain"` problem (self-rated, no engine change), laid out like this:

- `problem.md`: **Goal** (one sentence), **Source** (the files, data, commands or config the learner
  starts from, pasted in full so nothing has to be downloaded), **Task** (numbered steps), and **What to
  write in `answer.md`** (for example the final command or file, and the one line of output that proves it worked).
- `answer.md`: the expected solution (the finished config, query, command or file) and a
  **self-check list** of observable results ("the container listens on 8080", "the second run prints
  `0 rows`"). Give exact tool output only when the chapter captured it or you ran the tool yourself and
  pasted the real output. If neither is true, describe the result in words. Never invent output.
- `hints.md`: at least 2 hints, from a guiding question to the one line of pseudocode or the one
  command that unblocks the learner. `solution.md` and `mistakes.md` as usual (mistakes = the errors the
  real tool really gives, if you have seen them).
- Do not set `assessment` on a lab (that is for the one explain problem of the module). Plans mark them
  `LAB`; keep them to about 2-4 per module and write a testable text or model-based problem first
  whenever one exists. A lab is the last step, not a replacement for tests.

## DSA site problems

To map LeetCode, Codeforces or CSES problems into a DSA module, create
`content/dsa/<module folder>/external.toml`:

```toml
[[problem]]
site = "leetcode"
key = "two-sum"
title = "Two Sum"
url = "https://leetcode.com/problems/two-sum/"
minutes = 20
```

The daily plan then includes them, and they count as done once you sync or log them.
