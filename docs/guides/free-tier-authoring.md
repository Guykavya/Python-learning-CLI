# Writing problems with a free AI chatbot

Use this if Claude Code is no longer available. A free chatbot (claude.ai free, ChatGPT free,
Gemini, etc.) cannot see your folder or write files. It only produces text. So **you** are the
hands: you copy its output into files and run `./learn validate`. This guide keeps that work in
small, safe pieces, and it is the way the remaining problems can be written.

## What is already done (check before you start)

- **Chapters:** every module in the status table of [docs/plans/README.md](../plans/README.md) already
  has a `chapter.md`. Writing chapters is not needed for those modules. (If a chapter is ever missing,
  write it in parts, as described in "Chapters" at the end.)
- **Problems:** the status table in `docs/plans/README.md` lists which modules are written and which
  are not. Its suggested order is the order to follow.
- **Plans:** each unwritten module has `docs/plans/<id>-problem-plan.md`. It lists every problem (number,
  title, tier, kind, the idea and what the tests check) and a **★ core set**. Write the ★ problems first.

**Do not make your own plan.** The plan is the list. Refer to it in every message.

## Rules the chatbot must follow (the ones it breaks most)

1. **Python 3.11 must parse.** No `type X = ...` statements, no `def f[T]` generics, no backslash inside
   `{...}` of an f-string, no same quote character inside `{...}`. Put the value in a variable first.
2. **Only features from this module or earlier.** Check the `requires:` line in the syllabus entry.
3. **Function style** (from core.06 on): `from solution import f`. Script style only before core.06.
4. **Every assert has a message** that names the likely mistake.
5. **`starter.py` must FAIL** (a stub). **`reference.py` must PASS.**
6. **Trace problems:** `expected.txt` comes from a careful hand trace. Mark tests with `⚠ HAND-TRACE`
   in the plan as "work it out on paper, then run it".
7. **No network, no downloads, no `pip install`, no real Postgres, Redis, Docker, Excel, or LLM API.**
   Seed all randomness. Keep data small (≤ 5,000 rows) and models tiny.
8. **Never hard-code numbers that come from a library's randomness or training.** Compare with the library,
   a slow obvious version, or a property (shape, sums to 1, loss went down).
9. **Do not print DataFrame or array reprs** in traced code. Print `.tolist()`, `int(...)`, or `f"{x:.2f}"`.
10. **Exactly one problem each** with assessment `explain`, `trace`, `fix`, `build`. The `build` problem is
    usually the module project, the last one in the plan.
11. **Do not invent output.** If the expected value cannot be worked out by hand, say so: write "(to check)".
12. **Needs a real outside tool?** Write a LAB problem (kind explain, source + task + expected solution + self-check
    list), never a fake test. Layout: `docs/guides/authoring.md`, "Lab problems".

## Step 1. Setup prompt (paste this first, in a NEW chat for each module)

Fill the `<...>` parts from the plan and the syllabus.

```text
I am writing exercises for an offline Python course. You only produce text; I copy it into files
and run the tests myself.

Module: <id and title>. Problems to write: <paste the plan lines for the batch>
Features allowed: <paste the requires: line and this module's topics>

Rules:
- Target Python 3.11. No `type` statements, no PEP 695 generics, no backslash or the same quote
  inside f-string braces.
- Function style: tests do `from solution import <name>`. Every assert has a message naming the
  likely mistake.
- starter.py is a stub that must FAIL; reference.py must PASS.
- No network, no downloads, no pip install. Seed all randomness. Tiny data.
- Do not invent program output. If you cannot work out an expected value by hand, write "(to check)".
- Reply with only the files asked for, each under a heading with its path.
Reply "ready" if you understand.
```

## Step 2. Create the folders (no AI needed)

The engine makes the empty folders and templates, in plan order:

```bash
./learn new <id> "<title from the plan>" --tier <tier> --kind <kind>
```

Then fill the files with the chatbot. Each problem needs `problem.toml`, `problem.md` (with an example),
`hints.md` (at least 2 hints, from a guiding question to pseudocode), `solution.md`, `mistakes.md`, and for
code problems `starter.py`, `reference.py`, `test_solution.py`. Trace problems have `expected.txt`;
explain problems have `answer.md`.

## Step 3. Write a batch of 3–5 problems

Show the chatbot **one finished problem of the same track** first, so it copies the layout. Use the
first problem written in that track as the sample. (The ml track has no finished problem yet. Use a
finished problem from the nearest track, da or llm, and the plan's testing notes.) Open the folder and paste
`problem.toml`, `problem.md`, `hints.md`, `solution.md`, `mistakes.md`, `starter.py`, `test_solution.py`,
`reference.py`. Then:

```text
Here is one finished problem. Copy this exact layout and style.
Now write problems p001, p002, p003 from the plan lines below. For each one give every file,
each in its own code block headed by the file path. Follow the rules in my setup prompt.
<paste the plan lines for these problems>
```

Ask for **several files in one reply**, not one file per reply.

## Step 4. Validate after every batch (no AI needed)

```bash
ulimit -v 1000000; ./learn validate <id> | tail -20
```

It lists only the failures. For each failing problem, send the chatbot:

```text
This problem fails validation with: <paste the message>.
Here are test_solution.py and reference.py: <paste both>.
Decide whether the test or the reference is wrong according to problem.md, and fix only that.
```

Check the problem statement yourself before you accept the fix. **A wrong test is worse than a
missing problem.** For trace problems, run the code and compare with `expected.txt` yourself.

Then tick each validated problem in the plan: add ✅ after its title. The next session starts from the first
unticked problem.

## Step 5. Quality gate (after each module, before you call it done)

`learn validate` proves that the tests agree with the reference and that no file is still the empty `learn new`
template. It does not prove that the problem teaches well. So, for each finished module:

- Add a line at the top of its plan: `Written with: <chatbot and model>, <date>`. This is the model log.
  The quality audit (planned for after all modules are written) reads this first.
- Read three problems: check that the `problem.md` example matches the tests, that the hints lead to the
  solution without giving it away, and that `mistakes.md` names real traps.

## Step 6. Done when

- `./learn validate <id>` says all problems are valid.
- The count equals `problems:` in `syllabus.yaml` (or the count you decided to keep; see below).
- Exactly one problem each with assessment explain, trace, fix, build.
- The status table in `docs/plans/README.md` is updated.

## If you run out of messages mid-module

You can always stop with a half-finished module. Validated problems are usable at once. Tick them in the
plan, so the next chat knows where to continue. Write the ★ core set first. Quality over quantity: 20
good problems beat 50 shaky ones. You may lower `problems:` in `syllabus.yaml` to the number actually
written, and say so in the status table.

## If a chapter is missing (rare)

Ask for the chapter in parts of about 300 lines each: "Write chapter part 1: sections `## 1.` to `## 3.`".
Format: `## N. Title` for main sections, `### ` for subsections. "Try it" answers go inside
`<details><summary>Answer</summary>` … `</details>`, with the opening tag on one line and the closing tag on
its own line. Run every example yourself, and paste only real output. Use Python 3.11 rules.

## Tips that save messages

- Paste only the failing file and the error, not the whole chat.
- A new chat for each module. Long chats get confused.
- Always say "continue" when a reply stops mid-way, then paste the rest into the same file.
- If the daily message limit is hit, stop and carry on tomorrow. Every finished file is already saved.
- On a low-RAM machine, keep `ulimit -v 1000000` before running validation.
- Prefer a chatbot with a code sandbox, and ask it to run the tests before it gives you the answer.
