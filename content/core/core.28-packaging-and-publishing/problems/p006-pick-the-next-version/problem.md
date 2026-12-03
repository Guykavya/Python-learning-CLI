# Pick the next version

A release is a list of changes, and the **biggest** change decides the next version number (chapter section 2.3).
Write `next_version(current, changes)`.

- `current` is a final release `MAJOR.MINOR.PATCH` (three plain numbers, such as `1.4.2`).
- `changes` is a list (or tuple) of words, each one `"breaking"`, `"feature"` or `"fix"`. It may be empty and may
  repeat words; the order does not matter.
- Return the next version as text.

**From 1.0 on** (`MAJOR` is 1 or more), the usual SemVer rule: the biggest change decides, and the lower numbers
reset to 0.

| Biggest change | Bump | Example from `1.4.2` |
|---|---|---|
| `breaking` | major | `2.0.0` |
| `feature` | minor | `1.5.0` |
| `fix` | patch | `1.4.3` |

**Before 1.0** (`MAJOR` is 0) the project says "the interface is not stable", and this problem uses the common
convention:

| Biggest change | Bump | Example from `0.4.2` |
|---|---|---|
| `breaking` | **minor** | `0.5.0` |
| `feature` or `fix` | **patch** | `0.4.3` |

The major number never changes while it is 0 (going to `1.0.0` is a decision you take by hand).

**Other rules**

- No changes at all (`[]`): return `current` unchanged.
- A numbers-as-numbers bump: `0.9.4` with a breaking change gives `0.10.0`.
- `ValueError` if `current` is not a plain `MAJOR.MINOR.PATCH` release (pre-releases such as `1.5.0rc1`, post-releases,
  dev releases, any other text). Check this **first**, even when `changes` is empty.
- `ValueError` if a change is not one of the three words (for example `"bug"`).

**Example**

```python
next_version("1.4.2", ["fix", "fix", "feature"])      # '1.5.0'
next_version("1.4.2", ["fix", "breaking", "feature"]) # '2.0.0'
next_version("0.9.4", ["fix", "breaking", "feature"]) # '0.10.0'
next_version("1.4.2", [])                             # '1.4.2'
```
