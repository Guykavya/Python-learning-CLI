## Hint 1

Start from the question "what must an installer do with this file before the package works?". A zip that only has to be
unpacked and a tar that holds source plus a recipe need very different amounts of work. For the immutable version, think
about what a lock file stores next to the version number, and what would happen to that promise if the file behind the
version could change.

## Hint 2

```
wheel : ready to unpack into site-packages; no build step; needs a matching tag (py3-none-any, or cp311-...-linux)
sdist : source + pyproject.toml; the installer must BUILD it first (run the backend, maybe compile); works anywhere
install speed: wheel = copy files; sdist = build then copy
immutable: lock file = version + hash; if a version could change, the hash would no longer mean anything
           (and a stolen account could swap code that people already trust)
typo after upload: new version 1.0.1 (or .post1); yank = hide from new installs but keep the number; delete does not free the number
```
