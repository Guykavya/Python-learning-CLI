## Approach

A key is a tuple whose parts compare in the order of importance: release, pre-release, post-release, dev. A regular
expression with named groups splits the text. Each missing part becomes an extreme value so that "absent" lands in the
right place: no pre-release ranks above `rc` (a final release), but a dev-only release ranks below `a`.

## Code

```python
import re

PATTERN = re.compile(
    r"^v?(?P<release>\d+(?:\.\d+)*)"
    r"(?:[-_.]?(?P<pre>a|b|rc)[-_.]?(?P<pre_n>\d+))?"
    r"(?:\.post(?P<post>\d+))?"
    r"(?:\.dev(?P<dev>\d+))?$"
)
PRE_RANK = {"a": 0, "b": 1, "rc": 2}


def parse_version(text):
    match = PATTERN.match(text.strip().lower())
    if not match:
        raise ValueError(f"not a valid version: {text!r}")
    release = [int(part) for part in match["release"].split(".")]
    while len(release) > 1 and release[-1] == 0:
        release.pop()
    pre, post, dev = match["pre"], match["post"], match["dev"]
    if pre:
        pre_key = (PRE_RANK[pre], int(match["pre_n"]))
    elif dev and not post:
        pre_key = (-1, 0)
    else:
        pre_key = (3, 0)
    post_key = -1 if post is None else int(post)
    dev_key = float("inf") if dev is None else int(dev)
    return (tuple(release), pre_key, post_key, dev_key)
```

## Complexity

O(n) in the length of the text (one regular-expression match).

## Another way

The `packaging` library (`from packaging.version import Version`) does all of this, with epochs and local labels, and
`Version("1.0") == Version("1.0.0")`. In real projects use it; writing the parser once shows you why the order is
what it is.
