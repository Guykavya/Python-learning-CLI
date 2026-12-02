# A registry with aliases

Chapter section 4.1. A model registry gives a model a name, numbered **versions**, and movable **aliases** such as `champion` (the version
that serves traffic). Promoting and rolling back are just moving a label. MLflow has no `rollback` call (you set the alias again), so this
tiny registry adds one that remembers where `champion` used to point.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
class Registry:
    def __init__(self):
        self.versions, self.aliases, self.history = [], {}, []

    def register(self, run):
        self.versions.append(run)
        return len(self.versions)

    def set_alias(self, alias, version):
        self.aliases[alias] = version

    def promote(self, version):
        self.history.append(self.aliases.get("champion"))
        self.aliases["champion"] = version

    def rollback(self):
        self.aliases["champion"] = self.history.pop()

    def show(self):
        print({v: sorted(a for a, ver in self.aliases.items() if ver == v) for v in range(1, len(self.versions) + 1)})


r = Registry()
print(r.register("logreg-1"), r.register("gbm-3"))
r.set_alias("champion", 1)
r.set_alias("challenger", 2)
r.show()
r.promote(2)
r.show()
print(r.register("logreg-big"))
r.set_alias("challenger", 3)
r.show()
r.promote(3)
r.show()
r.rollback()
r.show()
r.rollback()
r.show()
try:
    r.rollback()
except IndexError:
    print("nothing to roll back")
print(r.aliases, r.history)
```

## Example

After `r.register("a")` and `r.set_alias("champion", 1)`, `r.show()` prints `{1: ['champion']}`.

## After you answer

In the program `set_alias("champion", 1)` does not touch `history`, but `promote` does. Why does a rollback after `set_alias` have
nothing to go back to, and which of the two would a real deployment use?
