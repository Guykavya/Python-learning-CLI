**1. The rule.** If `a == b` is `True`, then `hash(a)` must equal `hash(b)`. The reverse is not
required: two different objects may share a hash (a *collision*) and are then told apart with `==`.

**2. How a dict or set uses both.** To look up a key, Python first computes `hash(key)` and uses
it to jump straight to one small group of slots (a "bucket"). Only the entries in that bucket are
compared with `==`. The hash is a fast way to narrow the search; `==` is the final judge.

**3. What goes wrong in `Version`.** `hash(self.text)` is the same for equal texts, but here `__eq__`
compares *numbers* (`"1.0" == "1.00"` gives equal versions) while the hash uses the *text*.
`Version("1.0")` and `Version("1.00")` are equal, but their hashes differ. So after
`seen = {Version("1.0")}`, the check `Version("1.00") in seen` computes a different hash, jumps to a
different bucket, never meets the stored object, and says `False`, even though `==` would say `True`.
A set can even hold both: `len({Version("1.0"), Version("1.00")})` is 2 for two "equal" versions.

**4. The fix.** Hash exactly what `__eq__` compares: `hash(self.parts)` where `parts` is the tuple
of numbers. In general: `__hash__` should be built from the same fields as `__eq__`
(`hash((self.a, self.b))`).

**5. Why unhashable by default.** A class that defines `__eq__` without `__hash__` gets
`__hash__ = None`. Python prefers an honest "unhashable" error to a silently wrong lookup, because
the inherited identity hash would break the rule above as soon as value equality is used.

**Checklist: your answer should mention**
- [ ] ★ Rule: `a == b` must imply `hash(a) == hash(b)`; equal hashes do not force equality
- [ ] Lookup: the hash picks a bucket, then `==` compares only the entries there
- [ ] ★ Mia's `__eq__` compares `parts` but `__hash__` uses `text`, so equal versions hash differently
- [ ] So `in` looks in the wrong bucket and gives `False`; the set can hold both (length 2)
- [ ] Fix: `return hash(self.parts)`: hash exactly the fields `__eq__` compares
- [ ] Defining `__eq__` alone sets `__hash__ = None`: an honest error beats wrong lookups

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
