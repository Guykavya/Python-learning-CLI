# Problem plan: core.29 GitHub Actions for Python projects (13 problems)

Status: PLAN (2026-12-03). Chapter not written. Function style. Ids `core.29.p001` … `p013`.

Rules for this module:
- Actions cannot run locally. Tests model workflows as **dicts** (the shape YAML parses to) and never use the network or parse YAML. Check first whether PyYAML is a dependency in `pyproject.toml`; if it is not, stay with dicts and teach the YAML-to-dict mapping in the chapter.
- Use the project's own `.github/workflows/ci.yml` as the worked example (read it, do not change it).
- Exactly one each of `assessment`: p003 trace, p007 fix, p009 explain, p013 build. LABs have none.
- Real run logs appear only if the learner captured them; the chapter never shows invented logs or timings. Numbers (billing multipliers, minutes) come from the problem text, not from memory.
- Do not repeat swe.09's CI section; link to it and stay Python specific.

Chapter outline: 1 What Actions is (events, workflows, jobs, steps, runners) · 2 A first CI workflow (uv, pytest, Ruff) · 3 Matrix builds · 4 Caching and `needs` · 5 Conditions (`if`) and outputs · 6 Secrets, permissions and fork pull requests · 7 Reading run logs and fixing failures · 8 Common traps (unpinned actions, `pull_request_target`) · 9 Project: a workflow generator and linter · Summary, Checklist, Further reading.

| # | Title | Tier | Kind | Idea / what the tests check | Ch. |
|---|---|---|---|---|---|
| 1 | Expand a matrix | drill | code | `expand_matrix(matrix, include, exclude)` returns the list of job combinations (cartesian product, `exclude` removes, `include` adds). | 3 |
| 2 | Does this event run the workflow? | drill | code | `triggers(workflow, event, branch)` for `on: push`/`pull_request` with `branches`, `branches-ignore` (fnmatch). | 1 |
| 3 | Trace: job order and failures | drill | trace | Predict the printed order, skips and results of a given simulation of jobs with `needs` when one job fails; exact output verified by running. | 4 |
| 4 | Order the jobs | drill | code | `job_levels(jobs)` groups jobs into parallel levels by `needs`; cycle raises `ValueError` naming the jobs. | 4 |
| 5 | A cache key | applied | code | `cache_key(os_name, python, lock_text)` returns `uv-<os>-<python>-<first 12 hex of sha256>`; same lock → same key, one changed byte → new key. | 4 |
| 6 | Lint a workflow | applied | code | `lint_workflow(wf)` returns sorted issues: no top-level `permissions`, `uses` not pinned (`@main`, `@master`), secrets printed with `echo`, `pull_request_target` with a checkout. | 8 |
| 7 | Fix: fill in ${{ }} expressions | applied | fix | Buggy `expand_expression(text, ctx)` for `${{ matrix.python }}` and `${{ github.ref }}`; learner fixes missing-key, spacing and nested-dot bugs. | 3, 5 |
| 8 | Evaluate an `if` | deep | code | `should_run(expr, ctx)` evaluates `success()`, `failure()`, `always()`, `github.ref == 'refs/heads/main'`, `&&`, `||`, `!`. | 5 |
| 9 | Explain: secrets and fork PRs | deep | explain | Why a fork PR has no secrets, `pull_request` vs `pull_request_target`, least-privilege `permissions`; rubric block at the end of `answer.md`. | 6 |
| 10 | Billable minutes | deep | code | `billed_minutes(jobs, multipliers)` rounds each job up to a whole minute and applies the runner multiplier given in the test; returns an int. | 7 |
| 11 | LAB: CI for a uv project | applied | LAB | Real, learner's throwaway repo: workflow with uv, pytest and Ruff; push, read the run, fix one failing step. Answer = the workflow file and the name of the failing step. | 2, 7 |
| 12 | LAB: matrix and cache | deep | LAB | Real: add a Python matrix and a cache; record both run durations yourself and say which job got faster. Numbers are the learner's own. | 3-4 |
| 13 | Project: a workflow generator | challenge | build | `make_workflow(spec)` builds the full workflow dict (python versions, OS list, steps); tests run `lint_workflow` on the result and check matrix size, `permissions: contents: read` and pinned actions. | 9 |

Tier mix: drill 4 · applied 4 · deep 4 · challenge 1. Kinds: code 8 (incl. build p013), trace 1, fix 1, explain 1, LAB 2.

Model: Sonnet, medium.
