# Problem plan: swe.11 Automation and scripting (30 problems)

Rules: [README.md](README.md) (shared rules R1–R5) and [dsa.07-problem-plan.md](dsa.07-problem-plan.md) (table format).
Function style (`main(argv)` returning an exit code for CLI problems). Ids `swe.11.p001`…`p030`.

**Mix:** 12 drill, 10 applied, 6 deep, 2 challenge. **Kinds:** 23 code, 4 trace, 3 explain.
**assessment:** explain = p011, trace = p009, fix = p016, build = p030.
**★ core set:** p003, p004, p006, p007, p009, p011, p016, p018, p021, p026, p027, p030 (outcome: automate a task you really do every week, safely and repeatably).

**Testing notes**
- **Libraries:** standard library + `click` (a dependency of Flask, always present). **Typer, rich and Playwright are not used** in any test: Typer and Playwright are not declared in `pyproject.toml` (Typer happens to be importable on this machine only as a side effect), and the chapter treats them as "Try it on your machine". A browser is never assumed.
- CLI problems expose `main(argv: list[str] | None = None) -> int` (Ch. 2.2); tests call it directly with `capsys`, and Click problems use `click.testing.CliRunner`. One test per tool also runs it as a real child process with `sys.executable` to check the exit code end to end.
- **All file work happens in `tmp_path`** (the chapter's `messy` fixture, Ch. 4). Times are injected (`now=`), never read from the clock, so "older than 30 days" is exact; file times set with `os.utime`.
- No real cron, Task Scheduler or systemd: scheduling problems work on crontab text and on the run wrapper's status files.
- Web automation (p022) talks to a local `http.server` on `127.0.0.1` port 0 started by the test (Ch. 10.2's practice page).
- E-mail is never sent: the chapter's `FakeTransport` (Ch. 9) records messages.

## A. What is worth automating, and script anatomy (Ch. 1–2)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Is it worth it? ✅ | drill | code | `worth_it(minutes_per_run, runs_per_year, minutes_to_build, minutes_to_maintain_per_year, years=3)` (Ch. 1.1) → `(worth, minutes_saved)`; break-even case; zero runs | Eight tests on the payoff formula, no bare asserts; the factor of 2 maintenance cost is given, so a boundary case (break-even) is covered. | Any equivalent formula passes; optional: parameterise the maintenance factor. |
| 2 | What is wrong with this script? ✅ | drill | explain | the chapter's first script (Ch. 2.1): hard-coded path, no dry run, `print` for errors, exit 0 on failure, works only from one folder; say what goes wrong for each and the fix (Ch. "Try it: what is wrong?") | Model answer about 625 words; no rubric for the issues to find (exit codes, streams, hard-coded paths). | List or rewrite both fine; optional: submit the corrected script too. |
| 3 | Exit codes and the two streams ✅ | drill | code | `main(argv)`: data to stdout, messages to stderr, 0 success, 1 runtime failure (missing folder), 2 usage error; `python tool.py ... | wc -l` must count only data lines (test checks `capsys` out/err separately) (Ch. 2.3–2.4) | Exit codes and two streams tested via main and as a real program; 4 bare asserts on list results. | Any argparse or manual parsing passes; stretch: add --count or JSON output. |

## B. A real tool with argparse: `tidy` (Ch. 3–4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 4 | The `tidy` parser ✅ | drill | code | `build_parser()` with subcommands `organize FOLDER [--dry-run]`, `undo FOLDER`, `dupes FOLDER [--min-size N]`, a global `-v` count; `--help` exits 0; a missing subcommand exits 2 | Parser tests cover subcommands, -n/--dry-run, counted verbose and exit codes; 4 bare asserts on Namespace fields. | Any argparse layout passes; optional: add a mutually exclusive group. |
| 5 | Where does each file go? ✅ | drill | code | `category_for(path)` (case-insensitive extension map, default `other`) and `unique_destination(dst)` → `a (1).txt`, `a (2).txt`; never returns an existing path | Name collision counters and double suffix covered; no bare asserts. | Counter format pinned (name-1.ext?) so state it clearly; optional: other suffix styles. |
| 6 | Plan, then move, with a dry run ✅ | applied | code | `plan_moves(root)` skips hidden files and the category folders; `apply_moves(moves, root, dry_run)` writes a JSON undo log; dry run changes nothing on disk (the test snapshots the tree) | Plan-then-apply with dry run and journal tested; 2 bare asserts on bytes and results. | Plan as list of tuples or dataclass passes; stretch: add progress callbacks. |
| 7 | Twice is harmless, undo is exact ✅ | applied | code | running `organize` twice moves nothing the second time; `undo(root)` restores every file to its original path and removes the log; the chapter's tests of Ch. 4 adapted (Ch. "Try it: the test that proves it") | End to end idempotence and exact undo tested; 13 of 30 asserts bare on return codes and text. | Journal format free; stretch: partial undo. |
| 8 | Find duplicates by content ✅ | deep | code | `find_duplicates(root, min_size)`: group by size first, then SHA-256 in chunks; names do not matter; empty files ignored by default; results sorted for a stable answer | Hash-by-size-first approach tested incl. symlinks and empty files; one bare assert. | Any grouping strategy passes; optional: partial hashing. |
| 9 | What does argparse make of it? ✅ | drill | trace | `assessment = "trace"`. `⚠ HAND-TRACE` 6 command lines against the `tidy` parser (`-vv organize x`, `organize --dry-run`, `dupes x --min-size abc`, …); write the resulting `Namespace` fields or `exit 2`; confirm by running when writing | The parser block is not a program, so I checked expected lines by reasoning only; the sample answer line starts at 0 while questions start at 1. | Exact line match, all-or-nothing; allow Namespace repr variants. |

## C. Click (Ch. 5)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 10 | The same tool in Click ✅ | applied | code | `cli` group with `organize` and `undo` commands, `click.Path(exists=True, file_okay=False)`, `--dry-run` flag; calls the **same** functions as the argparse version; tested with `CliRunner` (exit codes, output) | Click CliRunner tests cover help, version, confirm and library calls; 4 bare asserts on output lines. | Click or Typer both fine if tests only use CliRunner; optional: compare against argparse. |
| 11 | Keep the command line thin ✅ | applied | explain | `assessment = "explain"`. Why the logic lives in plain functions and the CLI layer only parses and prints: testing without a terminal, two front ends (argparse and Click) for one core, reuse in a scheduled job (Ch. 5.4, "Try it: spot the thin layer"); checklist | Model answer about 530 words; no rubric on thin CLI versus library. | Bullets or code sketch fine; optional: refactor their own script. |

## D. Files and folders (Ch. 6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 12 | Write a file so a crash cannot break it ✅ | drill | code | `atomic_write_text(path, text)` via a temp file in the same folder, `flush` + `os.fsync`, `os.replace`; a simulated crash before replace leaves the old content (Ch. 6.3) | Atomic write with crash points and fsync tested; 2 bare asserts on text and path. | Temp file plus os.replace is the intended path; tests inject crash points. |
| 13 | Delete old files, safely ✅ | deep | code | `delete_older_than(root, days, now, dry_run=True)`: only regular files inside `root` (`is_inside`, Ch. 6.4), never follows symlinks out of the folder, dry run by default, returns what it would delete; a `root` of `/` or the home folder is refused | Safe deletion with dry run default, root and home refusals, and symlinks; 2 bare asserts on lists. | Any traversal passes; stretch: size caps or trash instead of delete. |
| 14 | What changed since last time? ✅ | applied | code | `snapshot(root)` → `{relpath: (size, mtime_ns)}`; `changes(old, new)` → added, removed, modified, sorted (Ch. 6.5) | Snapshot compare with mtime and size tested; 2 bare asserts, plus the same-size-new-mtime case. | dict snapshot is pinned; optional: hash-based changes. |
| 15 | Path traps ✅ | drill | trace | `⚠ HAND-TRACE` 6 `pathlib` expressions (`Path("data") / "/etc"`, `.suffix` of `"a.tar.gz"`, `.stem`, `glob("*")` with a hidden file, `with_suffix("")`, `resolve()` of `..`); write each result (Ch. 6.2) | Output matches running the program (machine-checked, 6 lines). | Exact line match; add a Windows-path variant. |

## E. Running other programs (Ch. 7)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 16 | Fix the injection ✅ | applied | code | `assessment = "fix"`. `count_lines(filename)` builds `subprocess.run(f"... {filename}", shell=True)`; a file named `x; echo HACKED` runs a second command. Fix with a list of arguments (child is `sys.executable -c ...`), no shell; tests with spaces, quotes and `;` in names (Ch. 7.1, "Try it: fix the injection") | Fix-style injection with six payloads; no bare asserts; tests also check no shell and timeout. | Any list-argument fix passes; hint ladder should mention subprocess list form. |
| 17 | Run with a timeout and a useful error ✅ | deep | code | `run_tool(args, timeout)`: `capture_output`, `text=True`, `check=True`; a timeout or a non-zero exit becomes `ToolFailed` with the command, the code and the **last 5 lines** of stderr; the child is a small Python script that sleeps or fails | Timeout test spawns a real 30 s sleeping child process and relies on kill; slow if the timeout is wrong; 1 bare assert. | Any message wording containing command, code and stderr tail passes; stretch: retries. |

## F. Configuration and logging (Ch. 8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 18 | Defaults, file, environment, flags ✅ | applied | code | the chapter's `load(path=None, env=None)` (Ch. 8.1) extended with CLI overrides: defaults < TOML file (`tomllib`) < environment `TIDY_*` < flags; types converted; unknown keys in the file reported | Four-layer precedence with sources tested; 6 bare asserts on sources dict; unknown keys reported. | Any structure passes; optional: type conversion registry. |
| 19 | Where does this value go? ✅ | drill | trace | `⚠ HAND-TRACE` 5 settings given in different places; write the final value of each and its source (Ch. "Try it: where does this value go?") | The snippet uses load from p018, so I could not run it standalone; expected values unverified by me. | Exact line match; ask the learner to change one input and predict again. |
| 20 | Logging that helps at 3 a.m. ✅ | drill | code | `setup_logging(verbose, logfile, stream)` (Ch. 8.2): console WARNING/INFO/DEBUG by `-v` count, the log file always DEBUG with timestamps, no duplicate handlers when called twice | Logging setup tested for levels, handlers and no duplicates; no bare asserts. | Any handlers pass; stretch: rotating file handler. |

## G. Data and web automation (Ch. 9–11)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 21 | From a CSV to a weekly e-mail ✅ | applied | code | `summarize(csv_text)` → totals per category and **bad rows reported, not hidden** (line numbers); `build_email(totals, bad_lines, sender, to)` with `email.message.EmailMessage`; `send(msg, transport)` with the fake (Ch. 9, "Try it: test the bad-row rule") | CSV to e-mail with bad row rule tested; 5 bare asserts on lists and headers. | EmailMessage and fake transport are pinned; optional: HTML part. |
| 22 | Web automation without a browser ✅ | applied | code | against the test's local server: `fetch_books(base_url)` with a timeout, follows the "next page" links, parses titles and prices with `html.parser` (the chapter's `BookParser` style); a 500 page raises with the URL | HTML parsing with a fake fetch and a 2 s sleep in the fake for the timeout case; no bare asserts. | html.parser pinned by the chapter; optional: use regex or another parser. |
| 23 | Wait for the right thing ✅ | deep | explain | browser automation (Playwright, read-only here): why `sleep(3)` is flaky, what to wait for instead (an element state, a network response), why text locators beat CSS paths (Ch. 11.4–11.5, "Try it: wait for the right thing") | Model answer about 480 words; Playwright is not installed, so the rubric is conceptual only. | Prose or code sketch fine; optional: rewrite a brittle script. |

## H. Scheduling and reliable jobs (Ch. 12–13)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 24 | Read a crontab line ✅ | drill | trace | `⚠ HAND-TRACE` 5 crontab lines (`*/15 * * * *`, `0 9 * * 1-5`, `30 2 1 * *`, `@reboot`, a line with `%`); write in words when each runs and one problem with the last (Ch. "Try it: read a crontab line") | Five crontab lines, no program, so no machine check; the percent escape row is the trap. | Exact line match; add a PATH question. |
| 25 | A crontab line that works under cron ✅ | drill | code | `cron_line(schedule, python, script, log)`: absolute interpreter and script paths, `cd` to the project, both streams appended to the log (`>> log 2>&1`), `%` escaped; relative paths raise `ValueError` (Ch. 12.2) | Cron line builder tested for escaping and relative paths; 1 bare assert on @reboot. | Any quoting passes; stretch: add MAILTO. |
| 26 | Never run two at once ✅ | deep | code | `single_instance(lock_path)` context manager (Ch. 12.4): creates the lock with `O_CREAT | O_EXCL`, writes the pid, raises `AlreadyRunning`; a stale lock whose pid is not alive is taken over; the lock is removed on exit even after an exception | Lock file with stale takeover tested, plus a real second process with sleep 60; 3 bare asserts on lock existence. | O_EXCL or flock both fine if pid logic is kept; optional: fcntl variant. |
| 27 | Record every run, and notice silence ✅ | deep | code | `run_job(name, fn, status_dir, now)` writes `{name}.json` atomically with start, end, ok, error (Ch. 13.1); `problem_with(status_file, max_age_hours, now)` → `None`, `"failed"`, `"stale"` (dead-man's switch, Ch. 13.2) | Run recording and dead-man switch tested; 4 bare asserts on JSON fields. | Any file layout passes; stretch: send an alert through a notifier. |
| 28 | Catch up after downtime ✅ | challenge | code | `missed_days(last_success, now)` and `run_daily(job, state_path, now)`: runs each missed day once, in order, idempotently (a day already done is skipped), stops at the first failure and resumes from it next time (Ch. 13.3–13.4) | Catch-up logic across month boundaries tested; 6 bare asserts on date lists. | Any state file passes; stretch: backfill limits. |

## I. The suite (Ch. 14–16)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 29 | A task registry ✅ | applied | code | `@task("name")` decorator filling a registry; `main(argv)` with `list`, `run NAME [args]`; unknown task → exit 2 with the list; each task wrapped by p027's `run_job` (Ch. 15, the chapter's `task(name)`/`check_disk`/`hello`) | Registry with decorator, list and run tested; 9 of 24 asserts bare on return codes. | Decorator or class registry passes; optional: plugin discovery. |
| 30 | Your personal automation suite ✅ | challenge | code | `assessment = "build"`. `auto` with three tasks: `tidy` (organize with dry run and undo), `report` (CSV → e-mail through a transport), `cleanup` (old files, dry run by default); shared settings (file + env + flags), logging, single instance, status files. Tests: each task end to end in `tmp_path`, dry runs change nothing, a second instance exits with code 3, a failing task leaves a `failed` status and exit 1, `--help` lists the tasks | Project with 54 asserts, 24 bare on exit codes and output; add messages naming the failing command. | Behavioural tests allow any layout; second level: add a new task of their own. |

## Module summary

- Bare asserts in 18 of 30 problems; worst: p030 (24 of 54), p007 (13 of 30), p029 (9), p018, p028 (6), p021.
- p017 and p026 spawn real child processes with 30 s and 60 s sleeps; check they are always killed and cannot hang CI.
- Trace rows p009 (parser block, not a program), p015 verified; p019 needs p018; p024 has no program.
- p009 answer example starts at 0 while questions start at 1; fix before use.

## Counts check

Tiers: drill 1, 2, 3, 4, 5, 9, 12, 15, 19, 20, 24, 25 (12); applied 6, 7, 10, 11, 14, 16, 18, 21, 22, 29 (10); deep 8, 13, 17, 23, 26, 27 (6); challenge 28, 30 (2). Total 30.
Kinds: trace 9, 15, 19, 24 (4); explain 2, 11, 23 (3); code 23.

## Risks and open questions

- p026: `os.kill(pid, 0)` to test "is the pid alive" does not work the same on Windows; the reference uses a small `pid_alive(pid)` helper with a Windows branch (`OpenProcess` via `ctypes`), or the test injects `is_alive`. Prefer injecting it.
- p013: creating symlinks in tests needs privileges on Windows; the symlink test is skipped there with `pytest.mark.skipif(os.name == "nt")`, and the other tests still run.
- p022's local server must serve the pages from strings in the test (no `.html` fixture files needed, R1).
