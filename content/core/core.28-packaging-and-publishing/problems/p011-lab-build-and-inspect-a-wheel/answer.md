**The commands**

```bash
mkdir -p ~/packlab && cd ~/packlab
uv init --lib wheellab
cd wheellab
# edit README.md (a heading and a sentence) and pyproject.toml (a real description, made-up authors)
uv build
ls dist
python3 -m zipfile -l dist/*.whl
tar -tzf dist/*.tar.gz
uvx twine check dist/*
touch src/wheellab/scratch_notes.txt
uv build --out-dir dist2
python3 -m zipfile -l dist2/*.whl
rm src/wheellab/scratch_notes.txt ; rm -r dist2
```

**The two files.** `uv init --lib` starts at version `0.1.0`, so you should see
`wheellab-0.1.0-py3-none-any.whl` (the wheel, a zip) and `wheellab-0.1.0.tar.gz` (the sdist). `uv build` builds the
**sdist first** and then builds the **wheel from the sdist** (section 5.1: if the wheel builds from the sdist, anyone
can build from it).

**Inside the wheel.** The import package `wheellab/` at the top level (no `src/`), and a folder
`wheellab-0.1.0.dist-info/` with at least `METADATA`, `WHEEL` and `RECORD`. **Inside the sdist** the source: `pyproject.toml`,
`README.md`, `PKG-INFO` and `src/wheellab/...`, so a `src/` folder is there. The exact list of other files (licence,
`entry_points.txt`, folder entries, `pyproject.toml.orig`) depends on your uv version and your project; trust your own
listing. For comparison, the chapter's real listing for `greetkit` is in section 5.3.

**The check.** For each file `twine check` prints one line that starts with `Checking dist/` and ends with
`PASSED`. The chapter's real output for its project was

```text
Checking dist/greetkit-0.1.0-py3-none-any.whl: PASSED
Checking dist/greetkit-0.1.0.tar.gz: PASSED
```

and yours has the same shape with `wheellab` in place of `greetkit`. If a line says `FAILED`, read the error under it:
it names the line of the README or the field that is wrong.

**The scratch file.** With the defaults of the `uv_build` backend, a file **inside the package folder**
(`src/wheellab/`) is shipped in both archives, so `scratch_notes.txt` appears in the wheel listing. Files outside the
package, such as a `tests/` folder or a `.env`, are not shipped by default (section 5.4). Other backends have other
defaults, so after any change you list the archive and read it.

**Self-check list.** You are done when all of these are true:

- [ ] `dist/` holds exactly two files: a name ending in `-py3-none-any.whl` and a name ending in `.tar.gz`, both with the same name and version
- [ ] You can say which one was built first and which was built from it
- [ ] The wheel listing shows `...dist-info/METADATA`, `.../WHEEL` and `.../RECORD`, and no `src/` entry; the sdist listing has `pyproject.toml` and `src/`
- [ ] `uvx twine check dist/*` printed one line per file, each ending in `PASSED`
- [ ] You saw the scratch file in the second wheel listing, then removed it and `dist2`
- [ ] Your `authors` line in the metadata holds nothing you want to keep private

**Checklist: your answer should mention**
- [ ] ★ The two file names: `name-version-py3-none-any.whl` and `name-version.tar.gz` (sdist built first, wheel built from it)
- [ ] ★ The `twine check` lines: one per file, each ending in `PASSED`
- [ ] The wheel holds the package without `src/` plus a `dist-info` folder with `METADATA`, `WHEEL` and `RECORD`; the sdist holds the source and `pyproject.toml`
- [ ] A file inside the package folder is shipped, in both archives (the scratch file), unless you exclude it
- [ ] `authors` and `description` are public metadata: check them before an upload

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
