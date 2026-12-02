## Approach

A linter is a small parser plus a few rules. The parser joins continued lines, removes comments and splits each instruction. The rules
need **order**: "the code is copied before the dependencies" only means something relative to the first `pip install`, and "runs as
root" depends on the **last** `USER`. So one pass over the instructions with a few pieces of state (`seen_pip`, `last_user`,
`stages`) gives every rule. Image names have a subtle part: a registry address can contain a port (`host:5000/team/python`), so the tag
is whatever follows the colon in the **last** path component.

## Code

The skeleton (the full version is in `reference.py`):

```python
for name, args in _instructions(text):
    words = [w for w in args.split() if not w.startswith("--")]
    if name == "FROM": ...        # pinned? remember the stage alias
    elif name in ("COPY", "ADD"): ...   # outside the context? whole project before pip install?
    elif name == "RUN": ...       # pip install without --no-cache-dir? mark pip seen
    elif name == "USER": last_user = words[0]
if last_user is None or last_user in ("root", "0"): found.add("runs-as-root")
return sorted(found)
```

## Complexity

Linear in the size of the Dockerfile.

## Another way

`hadolint` is the standard Dockerfile linter (rules like DL3007 "using latest is prone to errors", DL3042 "avoid cache directory with
pip install", DL3002 "last USER should not be root"). It parses the file properly, including heredocs and `ONBUILD`; a hand-written
check like this one is good for learning and for team-specific rules that no tool knows (for example, "every image must declare a
HEALTHCHECK").
