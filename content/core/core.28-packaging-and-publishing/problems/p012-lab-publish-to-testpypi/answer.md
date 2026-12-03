**The commands** (the project name `greetkit-xx1234` is an example; use your own)

```bash
uv build
uvx twine check dist/*
read -rs UV_PUBLISH_TOKEN          # paste the TestPyPI token; it is not shown
export UV_PUBLISH_TOKEN
uv publish --publish-url https://test.pypi.org/legacy/ dist/*
unset UV_PUBLISH_TOKEN
# new terminal, other folder:
uv venv cleantest
uv pip install --python cleantest/bin/python --index-url https://test.pypi.org/simple/ greetkit-xx1234
cleantest/bin/python -c "from importlib.metadata import version; print(version('greetkit-xx1234'))"
```

**What `answer.md` holds.** The install command from the last two lines, with your own project name, and the line the
`python -c` command printed: the version you set in `pyproject.toml` (for example `0.0.1`). The output of that one
command is a plain version number; it is the only output in the answer. The answer must **not** contain a token (a
token is the text `pypi-` followed by a long string of letters, digits, hyphens and underscores), a password or your
user name.

**The offline version.** The same answer, with the install command `uv pip install --python cleantest/bin/python dist/<wheel file>`
and the printed version, plus one sentence on what the real upload adds.

**Step 7 (uploading the same files again).** The index **refuses** it: a version, once uploaded, can never be uploaded
again, even if you delete the release (section 7.2). After a mistake you bump the version (`0.0.2`) and build again.

**A check you can run on your own `answer.md`** (it only looks at the shape; it cannot prove you did the lab):

```bash
python3 - <<'PY'
import re
text = open("answer.md").read()
print("looks like a token:", bool(re.search(r"pypi-[A-Za-z0-9_-]{16,}", text)))
print("has an install command:", "install" in text)
print("has a version line:", bool(re.search(r"^\s*\d+(\.\d+)+\S*\s*$", text, re.M)))
PY
```

The first line must say `False`, the other two `True`. If the first says `True`, remove the text **and revoke that token**.

**Self-check list.** You are done when all of these are true:

- [ ] `uvx twine check dist/*` said `PASSED` for both files before you uploaded (or, offline: you built and checked)
- [ ] The token was entered with `read -rs` (or the upload tool's prompt), never in a file or on a command line, and it is not in `answer.md`
- [ ] You uploaded to `https://test.pypi.org/legacy/` and not to the real PyPI (offline version: nothing was uploaded)
- [ ] You installed **from the index** (or the local wheel, offline), in a **new** environment, from a **different** folder
- [ ] The version printed is the one in your `pyproject.toml`
- [ ] You can say why the same files cannot be uploaded twice

**Checklist: your answer should mention**
- [ ] ★ The install command that uses `--index-url https://test.pypi.org/simple/` and your project name (offline: the local wheel path)
- [ ] ★ The version line printed by the clean install, equal to the version in `pyproject.toml`
- [ ] No token, password or user name anywhere in the answer
- [ ] Why you do the install in a clean environment and from another folder (it tests what a user gets)
- [ ] A version cannot be uploaded twice, even after a delete: the fix is a new number

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
