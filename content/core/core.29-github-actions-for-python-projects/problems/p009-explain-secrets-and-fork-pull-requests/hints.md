## Hint 1

Start from one question: **whose code is running**? A pull request from a fork brings its own workflow file and its own
code. Now compare the three events of the table in section 6.3: for each one, which workflow file runs, are secrets
available, and is the token read-only? Then ask what would happen if the file that runs were the stranger's, and the secrets
were available. For least privilege, think of the smallest right a test job needs.

## Hint 2

```
fork + pull_request        : stranger's code, no secrets, read-only token   -> secret prints as an empty text
pull_request_target        : base branch's workflow, secrets, write token    -> for labels/comments only
dangerous                  : pull_request_target + checkout of the PR head + run it -> stranger's code with your secrets
top of every workflow      : permissions: contents: read   (+ one job: id-token: write if it publishes)
masking                    : hides the exact text in logs only; a transformed secret is not hidden
pinning                    : @main moves, @v5 tag can be moved, @<40 hex> cannot
```
