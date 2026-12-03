# Trace: moves and clones

This is the `MiniOwner` class from section 4.3 of the chapter, a Python **model** of Rust ownership. Each
name is `"owned"`, `"moved"` or `"dropped"`. A move or clone needs an owned source; a `drop` ends an
owner's life. `show()` prints the valid names and the names that are gone, both sorted.

```python
class MiniOwner:
    """A tiny model of Rust ownership: each name owns a value, or has lost it."""

    def __init__(self):
        self.names = {}                       # name -> "owned" | "moved" | "dropped"

    def _need_owned(self, name):
        if self.names.get(name) != "owned":
            raise ValueError(f"use of moved or dropped value: {name}")

    def let(self, name):
        self.names[name] = "owned"

    def move(self, src, dst):                 # let dst = src;
        self._need_owned(src)
        self.names[src] = "moved"
        self.names[dst] = "owned"

    def clone(self, src, dst):                # let dst = src.clone();
        self._need_owned(src)
        self.names[dst] = "owned"

    def drop(self, name):                     # the owner goes out of scope
        self._need_owned(name)
        self.names[name] = "dropped"

    def show(self):
        valid = sorted(n for n, s in self.names.items() if s == "owned")
        gone = sorted(n for n, s in self.names.items() if s != "owned")
        print("valid:", valid, " gone:", gone)
```

Now this script uses it. Predict every line it prints **without running it**.

```python
m = MiniOwner()
m.let("x")
m.let("y")
m.move("x", "z")
m.show()
m.clone("z", "w")
m.drop("z")
m.show()
try:
    m.clone("z", "q")
except ValueError as exc:
    print("error:", exc)
m.move("y", "x")
m.show()
try:
    m.drop("y")
except ValueError as exc:
    print("error:", exc)
m.show()
```

**Example**: if the script were only `m = MiniOwner()`, `m.let("a")` and `m.show()`, it would print

```text
valid: ['a']  gone: []
```

(there are two spaces before `gone`). Write in `answer.txt` all the lines the script prints, in order
(6 lines), including the `error:` lines.
