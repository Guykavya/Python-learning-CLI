# Lab: publish to TestPyPI

**Goal.** Upload a practice package to **TestPyPI** (not the real PyPI) with your own account and token, then install
it from there in a clean environment and print the version you installed.

**This lab is optional.** It needs a TestPyPI account of your own (free, separate from PyPI) and an internet
connection. If you do not have an account, or do not want one, **do the offline version** instead (see the end of this
problem). Nothing in this course ever uploads for you: Claude and the tests never publish, and no test in this module
contacts an index.

**Three rules before you start**

1. **Never paste a token or a password** into `answer.md`, a chat, a file in a repository, a shell script or a terminal
   line that is saved in your history. A token is a secret (chapter section 7.3). If one leaks, revoke it at once in
   your account settings.
2. Use a project name that is **yours and unimportant**, for example `greetkit-` plus your initials and four random
   digits. Never use the name of someone else's project, and never a name that pretends to be one.
3. A version can **never be uploaded twice** (section 7.2). If an upload goes wrong, the fix is a new version number,
   so start at a version such as `0.0.1`, and expect to use `0.0.2` after a mistake.

**Source.** Start from the project of the previous lab, or make a new one in a **scratch folder outside this course**:

```bash
mkdir -p ~/publab && cd ~/publab
uv init --lib greetkit-xx1234        # use your own made-up name
cd greetkit-xx1234
```

Give it a README sentence and a real `description`, make the `authors` line something made up (it is public for ever),
and set `version = "0.0.1"`.

**Task.**

1. Create an account on `test.pypi.org` and, in its account settings, an **API token**. A token for one project can only
   be made once the project exists, so for the very first upload you may need a token for the whole account; replace it
   by a project token afterwards and revoke the first one.
2. Build and check: `uv build` and `uvx twine check dist/*` (previous lab). All lines must say `PASSED`.
3. Put the token in the environment of your terminal **without typing it into a command line**: run
   `read -rs UV_PUBLISH_TOKEN` (the characters do not show), paste the token, press Enter, then `export UV_PUBLISH_TOKEN`.
   It lives only in that terminal window.
4. Upload: `uv publish --publish-url https://test.pypi.org/legacy/ dist/*` (or
   `uvx twine upload --repository testpypi dist/*`, which asks for the user name `__token__` and the token).
5. Close the terminal window (or `unset UV_PUBLISH_TOKEN`). Open the project page on `test.pypi.org` and look at how the
   README is shown.
6. In a **new** terminal, in a **different folder**, make a clean environment and install **from TestPyPI**:

   ```bash
   uv venv cleantest
   uv pip install --python cleantest/bin/python --index-url https://test.pypi.org/simple/ greetkit-xx1234
   cleantest/bin/python -c "from importlib.metadata import version; print(version('greetkit-xx1234'))"
   ```

   (A package without dependencies installs with `--index-url` only. With dependencies you would also need
   `--extra-index-url https://pypi.org/simple/`, because TestPyPI does not have them.)
7. Think: what would happen if you ran the upload again with the same files? (Do **not** try it with a name that is not yours.)

**What to write in `answer.md`.** (1) The install command of step 6 (with your project name; it holds no secret), and
(2) the one line of output that shows the version (the number you set in `pyproject.toml`). **Do not write the token,
the password or your user name.** Add one sentence for step 7.

**If you do the offline version.** Skip the account. Do steps 2 and the clean install test of chapter section 4.2 with
the **local wheel**: `uv venv cleantest` and `uv pip install --python cleantest/bin/python dist/<your wheel file>`, then
the same `python -c` line from another folder. In `answer.md` write that install command (with the wheel file name) and the
printed version, and say in one sentence what the real upload would have added (a public project page, a number that
can never be reused).
