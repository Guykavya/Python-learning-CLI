# Trace: pyproject, lock and environment

The class below is a tiny **model** of how uv keeps three things in step. It is plain Python and
never runs uv.

- `wanted` plays `pyproject.toml`: a **minimum** version for each package.
- `locked` plays `uv.lock`: one **exact** version for each package.
- `installed` plays `.venv`: what is installed right now.

`lock()` keeps the old locked version when it still satisfies the minimum, and picks the newest
version from `NEWEST` only for new packages or when the old one is too old. `sync()` copies the lock
into the environment. `add()` and `remove()` do edit, lock and sync, like `uv add` and `uv remove`.

Predict every line the program prints **without running it**.

```python
NEWEST = {"requests": 5, "six": 3}


class MiniProject:
    def __init__(self):
        self.wanted = {}      # pyproject.toml: name -> minimum version
        self.locked = {}      # uv.lock: name -> exact version
        self.installed = {}   # .venv: name -> exact version

    def add(self, name, minimum):
        self.wanted[name] = minimum
        self.lock()
        self.sync()

    def remove(self, name):
        del self.wanted[name]
        self.lock()
        self.sync()

    def lock(self):
        new = {}
        for name, minimum in self.wanted.items():
            old = self.locked.get(name)
            if old is not None and old >= minimum:
                new[name] = old
            else:
                new[name] = NEWEST[name]
        self.locked = new

    def sync(self):
        self.installed = dict(self.locked)


def show(label, project):
    print(label, sorted(project.installed.items()))


p = MiniProject()
p.add("requests", 2)
show(1, p)
NEWEST["requests"] = 6
p.add("six", 1)
show(2, p)
p.wanted["requests"] = 6
p.sync()
show(3, p)
print(4, p.locked["requests"], p.wanted["requests"])
p.lock()
print(5, p.locked["requests"], p.installed["requests"])
p.sync()
show(6, p)
p.remove("six")
show(7, p)
p.remove("requests")
print(8, p.wanted, p.locked, p.installed)
```

**Example**: the first printed line is

```text
1 [('requests', 5)]
```

`add("requests", 2)` wrote the minimum 2, locked the newest version (5), and installed it.

Write in `answer.txt` all the lines the program prints, in order (8 lines).
