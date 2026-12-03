# Problem plan: core.28 Packaging and publishing (13 problems)

Status: PLAN (2026-12-03). Chapter not written. Function style. Ids `core.28.p001` … `p013`.

Rules for this module:
- Tests are pure Python and offline (`tomllib`, `zipfile`, `hashlib`, `fnmatch`). They never build, upload or contact an index.
- **Claude never publishes to PyPI or TestPyPI.** The chapter runs only `uv build`, a wheel listing and `twine check` in a scratch folder. The publish step is a LAB the learner does with their own account and token.
- Exactly one each of `assessment`: p004 trace, p008 fix, p010 explain, p013 build. LABs have none.
- Chapter output must be real; the TestPyPI step is described, with no invented output.
- Do not repeat core.13 sections 15-17 (pyproject anatomy, build); link to them.

Chapter outline: 1 What a release is · 2 Versions (PEP 440) and semantic versioning · 3 Metadata that PyPI needs · 4 Entry points and console scripts · 5 `uv build`: wheel vs sdist, what is inside · 6 Checking a build (`twine check`, a clean install test) · 7 TestPyPI vs PyPI, immutable releases, tokens and trusted publishing · 8 Changelog and release checklist · 9 Common traps · 10 Project: build a wheel by hand · Summary, Checklist, Further reading.

| # | Title | Tier | Kind | Idea / what the tests check | Ch. |
|---|---|---|---|---|---|
| 1 | Parse a version | drill | code | `parse_version(s)` returns a sortable key for `1.2.3`, `1.2.3rc1`, `1.2.3.post1`, `1.2.3.dev2`; ordering dev < a < b < rc < final < post. | 2 |
| 2 | Bump a version | drill | code | `bump(version, part)` for major / minor / patch; resets lower parts; rejects pre-releases with a clear `ValueError`. | 2 |
| 3 | Wheel file names | drill | code | `parse_wheel_name(name)` and `make_wheel_name(...)` for `{dist}-{version}-{py}-{abi}-{platform}.whl`; pure Python wheel `py3-none-any`. | 5 |
| 4 | Trace: what goes in the sdist? | drill | trace | Predict the printed file lists of a given mini build (include / exclude rules) for sdist and wheel; exact output verified by running. | 5 |
| 5 | Check the metadata | applied | code | `check_metadata(text)` reads pyproject with tomllib and returns sorted problems (missing name, version, description, readme, requires-python, license; bad version). | 3 |
| 6 | Pick the next version | applied | code | `next_version(current, changes)`: breaking → major, feature → minor, fix → patch; the biggest change wins; before 1.0 rules as stated in the problem. | 2 |
| 7 | Resolve an entry point | applied | code | `parse_scripts(text)` reads `[project.scripts]`; `resolve("pkg.mod:func")` returns `(module, attr)` and rejects malformed specs. | 4 |
| 8 | Fix: normalise a package name | applied | fix | Buggy `normalize_name` (PEP 503: runs of `-_.` become one `-`, lower case); learner fixes three bugs. | 3 |
| 9 | Which files ship? | deep | code | `select_files(files, include, exclude)` with `fnmatch` patterns; excludes win; sorted result; directories patterns end with `/`. | 5 |
| 10 | Explain: wheels, sdists and immutable releases | deep | explain | Why both exist, what installs faster, why a version can never be re-uploaded; rubric block at the end of `answer.md`. | 5, 7 |
| 11 | LAB: build and inspect a wheel | applied | LAB | Real: `uv build`, list the wheel, run `twine check`; answer = the two file names and the one line that proves the check passed. | 5-6 |
| 12 | LAB: publish to TestPyPI | deep | LAB | The learner's own account and token (never share it): publish, then install from TestPyPI in a clean environment; answer = the install command and the version printed. | 7 |
| 13 | Project: build a wheel by hand | challenge | build | `make_wheel(files, name, version)` returns bytes of a zip with `name-version.dist-info/{METADATA,WHEEL,RECORD}`; RECORD has `path,sha256=<urlsafe base64, no padding>,size`; tests open it with zipfile and recompute hashes. | 10 |

Tier mix: drill 4 · applied 5 · deep 3 · challenge 1. Kinds: code 8, trace 1, fix 1, explain 1, LAB 2 (build is p013).

Model: Sonnet, medium.
