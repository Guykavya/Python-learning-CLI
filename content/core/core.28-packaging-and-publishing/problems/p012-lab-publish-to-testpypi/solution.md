## Approach

Check the files, upload with a secret that only lives in the environment of one terminal, then prove the release works
by installing it from the index in a clean environment, far from the source folder.

## Code

See the commands and the self-check list in `answer.md`.

## Complexity

Not applicable.

## Another way

For releases done often, use **trusted publishing** (chapter section 7.3): you tell the index which workflow of which
repository may publish, and the workflow proves who it is with a short-lived identity token, so there is no long-lived
secret to steal. Chapter 29 builds such a workflow.
