**The command sequence**

```bash
uv init --bare --python 3.11
uv add -r requirements.txt
uv run app.py
uv pip list
rm -rf .venv
uv sync --locked
uv run app.py
# edit pyproject.toml: "six==1.17.0" -> "six==1.16.0"
uv sync --locked ; echo "exit code: $?"
uv sync --frozen ; uv pip list | grep six
uv lock
uv sync --locked
uv export --no-hashes -o requirements.lock.txt
```

**Step 1.** `pyproject.toml` ended up with

```text
dependencies = [
    "requests>=2.31,<3",
    "six==1.17.0",
]
```

The comments and blank lines of `requirements.txt` are gone; the specs are kept as written.

**Steps 2 and 3.** `uv run app.py` printed (versions are those of the day the chapter was written; yours may be newer
for `requests`, but `six` stays at the pinned `1.17.0`):

```text
requests 2.34.2
six 1.17.0
```

After `rm -rf .venv` and `uv sync --locked`, uv created `.venv` again and printed `Resolved 7 packages` followed by
`Installed 6 packages` with one `+ name==version` line for each of `certifi`, `charset-normalizer`, `idna`,
`requests`, `six` and `urllib3`. Running `app.py` again printed the **same two lines**. The versions came from
`uv.lock`: nothing was decided again, packages were only installed.

**Step 4.** The error, and its exit code (the author's real output):

```text
error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.
  cause: Requirements for `legacy==0.1.0` changed from `six==1.17` to `six==1.16`
```

(A hint line `To update the lockfile, run uv lock.` follows. The project name `legacy` is the name of the folder.)
The exit code was `1`.

**Step 5.** `uv sync --frozen` printed only `Checked 6 packages ...` and exit code 0; `uv pip list | grep six`
still showed `six 1.17.0`. `--frozen` **ignored `pyproject.toml`** and installed what the old lock says: the hand edit
was silently not applied.

**Step 6.** `uv lock` printed `Updated six v1.17.0 -> v1.16.0`. The next `uv sync --locked` printed
` - six==1.17.0` and ` + six==1.16.0` (one package out, one in) and succeeded. After this, `six` is `1.16.0`.

**Step 7.** In the exported file, the line below `idna==3.20` reads `# via requests`.

**When to use which:** `--locked` is for **checking**: CI and pre-commit, where a stale lock must fail loudly.
`--frozen` is for builds where the lock was already verified and you want uv not to look at `pyproject.toml` (and
it can hide a stale lock, so use it with care).

**Self-check list.** You are done when all of these are true:

- [ ] After `rm -rf .venv` and `uv sync --locked`, `uv run app.py` prints the same version lines as before
- [ ] The step-4 error mentions that `uv.lock` needs to be updated and the exit code is not 0
- [ ] After `--frozen`, `six` is still the **old** version; after `uv lock` and `uv sync --locked` it is the **new** one
- [ ] You can say in your own words why the first rebuild installed packages but did not choose versions

**Checklist: your answer should mention**
- [ ] ★ Rebuilding from `uv.lock` (`rm -rf .venv`, `uv sync --locked`) gives the same versions, with nothing re-resolved
- [ ] ★ `uv sync --locked` fails (exit code 1) when `pyproject.toml` and `uv.lock` disagree; `--frozen` ignores `pyproject.toml` and installs the old lock
- [ ] The fix is `uv lock` (which says what it updated) and then `uv sync --locked`
- [ ] Use `--locked` to check (CI); `--frozen` only when the lock is already verified
- [ ] The comments of `requirements.txt` do not survive the conversion; the specs do

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
