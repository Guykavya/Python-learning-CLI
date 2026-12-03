# Lab: build and inspect a wheel

**Goal.** Build a tiny project into a wheel and an sdist with `uv build`, look inside both files, and prove with
`twine check` that the metadata is fine.

This is a **lab**: it needs the real programs `uv` and `twine` (through `uvx`, which downloads `twine` once, so it
needs the internet), so no automatic test can check it. You check yourself against the list in the model answer.
Nothing in this lab uploads anything.

**Source.** Work in a **new scratch folder outside this course's folders**, for example `~/packlab` (uv installed,
core.25). Create a project and give it something to describe:

```bash
mkdir -p ~/packlab && cd ~/packlab
uv init --lib wheellab
cd wheellab
```

Then edit two files so the project page would have content (the chapter's section 3 explains each field):

- `README.md`: a heading and one sentence, for example `# wheellab` and `A tiny project for practising builds.`
- `pyproject.toml`: replace the placeholder `description` by a real sentence, and check the `authors` line. It may hold
  your real name and e-mail address from `git config`; for this lab, change them to something made up.

**Task.**

1. Run `uv build` in the project folder, then list `dist/`. What are the **two** file names? Which one is built first,
   and which one is built from it? (Read the messages `uv build` prints.)
2. List what is inside each file **without unpacking them**: `python3 -m zipfile -l dist/*.whl` for the wheel and
   `tar -tzf dist/*.tar.gz` for the sdist (the same job as the chapter's section 5.3 helper). Find the `dist-info`
   folder, and the three files `METADATA`, `WHEEL` and `RECORD`. Is there a `src/` folder in the wheel? In the sdist?
3. Run `uvx twine check dist/*`. Read every line.
4. Break something on purpose and look at the result: add a file `src/wheellab/scratch_notes.txt` with any text,
   run `uv build --out-dir dist2`, and list the wheel again. Is the scratch file inside? (Section 5.4 explains why.)
   Then delete it and the `dist2` folder.

**What to write in `answer.md`.** (1) The two file names of step 1, (2) three paths from the **wheel** listing
(the three dist-info files) and the answer to "is there a `src/` folder in the wheel and in the sdist?", (3) the
lines `twine check` printed (one per file), and (4) one sentence for step 4: was the scratch file shipped, and why.
