**Why both exist.** A **wheel** (`.whl`, a zip) holds what is needed to **run** the package: the import folder and the
`dist-info` metadata, with no tests and no `pyproject.toml`. An **sdist** (`.tar.gz`) holds the **source** and
`pyproject.toml`, which is what is needed to **build** again. `uv build` makes the sdist first and then builds the wheel
**from the sdist** (section 5.1), which proves that anyone who downloads the sdist can build it. The sdist is also what
people get when no wheel fits their platform, and what packagers and security reviewers read.

**Which installs faster.** The wheel. The installer only unpacks it into `site-packages` and writes a record
(`RECORD`, `INSTALLER`). An sdist must be **built** first: the installer creates an isolated environment, installs the
build backend named in `[build-system]`, runs it (possibly compiling code), and only then installs the resulting wheel.
That is slower, needs the build tools and, for compiled code, a compiler.

**Pure Python and compiled code.** The last three fields of the wheel name are tags: `py3-none-any` means pure Python, any
Python 3, any system, so **one** wheel serves everybody. A package with compiled code has tags such as
`cp311-cp311-manylinux_2_17_x86_64` (Python 3.11 on 64-bit Linux), so it needs **one wheel per Python version and
platform**; a platform without a wheel falls back to the sdist and a build.

**Immutable releases.** Once a file for a version is uploaded, that version can never be uploaded again, even if you
delete the release (section 7.2). Lock files and `--require-hashes` record the version **and the hash** of the file. If a
version could be replaced, the hash would mean nothing, builds would not be reproducible, and an attacker who took over an
account could swap code that people already trust. So the number stands for the same bytes for ever.

**A typo in the README after `1.0.0`.** Release a new version (`1.0.1`, or `1.0.0.post1` for a packaging-only fix);
you cannot re-upload `1.0.0`. **Yank** the bad release if it misleads: it stays on the index, but installers avoid it
unless somebody pins that exact version. **Delete** removes the release from view, but it does not free the number.
For a leaked secret, revoke the secret first, because the files were public.

**Checklist: your answer should mention**
- [ ] ★ The wheel is ready to unpack (no build step), the sdist is source that must be built first, so the wheel installs faster
- [ ] ★ A version can never be uploaded twice, even after deleting, because lock files and hashes rely on one version meaning one set of bytes
- [ ] The sdist is what the wheel is built from, and the fallback when no wheel matches the platform
- [ ] `py3-none-any` is one pure-Python wheel for everybody; compiled code needs one wheel per Python version and platform
- [ ] The fix for a typo is a new version (for example `1.0.1`); yank hides a release from new installs but keeps the number, and delete does not free it

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
