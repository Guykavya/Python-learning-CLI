# Problem plan: core.26 Ruff and pre-commit in practice (12 problems)

Status: PLAN (2026-12-03). Chapter not written. Function style (`from solution import f`). Ids `core.26.p001` … `p012`, folder `pNNN-slug`.

Rules for this module:
- Tests are pure Python and offline. They never run ruff, pre-commit or git (R2). The real tools appear only in the chapter (real captured output) and in the two LAB problems.
- Only Python features up to core.20 and `tomllib` (intro in the chapter). Regex (core.18) is allowed.
- Exactly one problem each with `assessment = "explain" | "trace" | "fix" | "build"`: p003 trace, p007 fix, p009 explain, p012 build. LABs have no `assessment`.
- Run ruff for real in the chapter via `uvx ruff` / `uv add --dev ruff` in a scratch folder; paste real output only.
- Do not repeat core.20 (it names the tools); link to it and teach the hands-on side.

Chapter outline (about 900-1,400 lines):
1 Linter vs formatter · 2 Install and run Ruff with uv · 3 Reading a rule code and a violation · 4 Configuring `[tool.ruff]` in pyproject.toml · 5 `--fix`, safe vs unsafe fixes, `ruff format` · 6 `# noqa` and per-file ignores · 7 Adopting Ruff in an old project · 8 pre-commit: config, hooks, what runs on commit · 9 Common traps · 10 Project: a tiny linter · Summary, Checklist, Further reading.

| # | Title | Tier | Kind | Idea / what the tests check | Ch. |
|---|---|---|---|---|---|
| 1 | Read the Ruff settings | drill | code | `ruff_settings(text)` reads `[tool.ruff]` and `[tool.ruff.lint]` with tomllib; returns line-length, select, ignore with defaults when missing (88, [], []). | 4 |
| 2 | Name the rule family | drill | code | `rule_family(code)` splits `E501` into prefix and number; maps E, F, I, B, UP, W to family names; unknown prefix returns "unknown". | 3 |
| 3 | Trace: a tiny lint run | drill | trace | Predict the printed violations of a short given mini-linter run over 6 lines (line length, trailing space); exact output verified by running it. | 3 |
| 4 | Is this rule on? | drill | code | `is_selected(code, select, ignore)`: Ruff prefix matching, the longest matching prefix wins (select `["E"]`, ignore `["E501"]`); tests include `ALL`-like empty cases. | 4 |
| 5 | Read a noqa comment | applied | code | `parse_noqa(line)` returns None, `"all"` or a set of codes for `# noqa`, `# noqa: E501,F401`, odd spacing and case; ignores `noqa` inside strings only when the problem says so. | 6 |
| 6 | Sort the imports | applied | code | `sort_imports(lines)` isort-lite: groups stdlib / third party / local (sets given), alphabetical, blank line between groups; tests check group order and stable duplicates. | 3 |
| 7 | Fix: which hooks run? | applied | fix | Buggy `hooks_to_run(hooks, changed)` ignores `files` / `exclude` regex and `types`; learner fixes three bugs. | 8 |
| 8 | Apply fixes safely | deep | code | `apply_edits(source, edits)` applies non-overlapping `(start, end, text)` edits from the end; overlapping edits raise `ValueError` and nothing changes. | 5 |
| 9 | Explain: formatter last | deep | explain | Why the formatter runs after the linter fixes, and what a "safe" fix is; rubric block at the end of `answer.md`. | 5 |
| 10 | LAB: add Ruff to a uv project | applied | LAB | Real: `uv add --dev ruff`, add config, fix 5 violations in a given file; answer = final config and the last `ruff check` line. | 2-5 |
| 11 | LAB: a hook that blocks a commit | deep | LAB | Real, in a scratch git repo: install pre-commit, make a bad commit fail, then pass. Output only if captured. | 8 |
| 12 | Project: a tiny linter | challenge | build | `lint(source, select, ignore)` implements E501 (len > 88), W291 (trailing whitespace), E711 (`== None`), F401-lite (import never used, by regex); honours `# noqa`; returns sorted `(line, col, code)`. | 10 |

Tier mix: drill 4 · applied 4 · deep 3 · challenge 1. Kinds: code 7 (incl. build p012), trace 1, fix 1, explain 1, LAB 2 (explain-kind).

Model: Sonnet, medium.
