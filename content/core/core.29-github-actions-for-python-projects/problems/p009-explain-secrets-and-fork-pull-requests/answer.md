**1. The secret is not in the log.** A fork is a copy owned by a stranger, and a pull request changes the code **and the
workflow file** that would run. If that run could use your secrets, anybody could write a step that prints them. So for a
`pull_request` from a **fork**, GitHub does not pass the repository's secrets, and the `GITHUB_TOKEN` is read-only. The
expression `${{ secrets.PYPI_TOKEN }}` is replaced by an **empty text**, so the step prints an empty line. The rule is
about **whose code runs**: code from somebody with no rights in the repository gets no secrets.

**2. `pull_request` or `pull_request_target`.** `pull_request_target` runs the workflow file from the **base** branch (your
trusted code, not the stranger's), with the secrets **available** and a token that can **write** by default. It exists for
jobs that must write to the pull request, such as adding a label or a comment. Use `pull_request` for tests and lint
(they need no secrets and the code is untrusted); use `pull_request_target` only for the label-style job, which never
runs the pull request's code.

**3. The classic mistake.** `pull_request_target` plus a **checkout of the pull request's code** (the head commit of the
fork), followed by running it (tests, a build script, even `pip install .`). Then the stranger's code runs **with your
secrets and a write token**: it can print or send them. The rule: a `pull_request_target` workflow never checks out and
runs the pull request's code.

**4. Least privilege.** At the top of every workflow write `permissions: contents: read`, and give more only to the one job
that needs it, and only the one right (for example `id-token: write` on the publish job). Masking is a convenience, not
a protection: a step can transform a secret (reverse or split it) and print it unmasked, and any step that runs your code
can send it anywhere; also give a secret only to the step that needs it.

**5. Pinned actions.** `@main` is the latest commit of a branch, so it changes with every commit and runs new code in your
workflow without you reading it. `@v5` is a tag, which the maintainer (or an attacker with the account) can move. A
**commit hash** points to one exact commit and never moves, so it is the safest (with a bot such as Dependabot to propose
updates).

**Checklist: your answer should mention**
- [ ] ★ A fork pull request runs untrusted code (a stranger's workflow file), so GitHub gives it no secrets and a read-only token; the secret expands to an empty text
- [ ] ★ `pull_request_target` plus a checkout and run of the pull request's code is the dangerous combination: untrusted code with secrets and a write token
- [ ] `pull_request_target` runs the workflow from the base branch with secrets available; use it only for jobs that write to the pull request (labels, comments); use `pull_request` for tests
- [ ] Write `permissions: contents: read` at the top, and raise a right only in the one job that needs it (least privilege); give a secret only to the step that needs it
- [ ] Masking in the logs is a convenience, not protection (a step can transform and print or send a secret)
- [ ] `@main` moves with every commit, a tag can be moved, a commit hash cannot: pin sensitive workflows to a hash

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
