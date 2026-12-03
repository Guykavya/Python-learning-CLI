# Bump a version

Semantic versioning (chapter section 2.3) says what the three numbers of `MAJOR.MINOR.PATCH` mean. Write
`bump(version, part)`, which returns the next version as text.

**Rules**

- `version` is a **final release** of exactly three numbers: `MAJOR.MINOR.PATCH`, for example `1.4.2` (numbers are
  plain digits, like `0` or `12`).
- `part` is `"major"`, `"minor"` or `"patch"` (lower case). Any other value raises `ValueError`.
- Bumping a level adds 1 to it and **resets every lower level to 0**: `1.4.2` with `minor` gives `1.5.0`.
- Numbers are numbers, not digits: `0.9.9` with `patch` gives `0.9.10`.
- A version that is **not** a plain `MAJOR.MINOR.PATCH` raises `ValueError`. This covers pre-releases (`1.5.0rc1`,
  `1.5.0a1`), post-releases (`1.5.0.post1`), dev releases (`1.5.0.dev1`), and any other text (`banana`, `1.2`).
  A pre-release is not bumped: you move it to the next `rc` or promote it. The **error message must contain the
  version text** that was refused, so the person can see which one it was.

**Example**

```python
bump("1.4.2", "minor")     # '1.5.0'
bump("1.4.2", "major")     # '2.0.0'
bump("0.9.9", "patch")     # '0.9.10'
bump("1.5.0rc1", "patch")  # ValueError: cannot bump '1.5.0rc1': it is not a plain MAJOR.MINOR.PATCH release
```
