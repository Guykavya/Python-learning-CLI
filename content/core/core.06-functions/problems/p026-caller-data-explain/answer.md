**1 and 2.**

- `f1` prints `[1, 2, 3]`. `lst` and `data` are two names for one list. `lst.sort()` is a
  method that **mutates** that list, so the caller sees it sorted.
- `f2` prints `[3, 1, 2]`. `sorted(lst)` builds a **new** sorted list, and `lst = ...`
  **rebinds** the local name to it. The caller's list was only read.
- `f3` prints `[3, 1, 2]`. `lst = lst[:]` rebinds `lst` to a copy, so the following `append`
  mutates the copy, which is thrown away when the function returns.
- `f4` prints `[3, 1, 2, 4]`. On a list, `+=` is an in-place extend: it **mutates** the shared
  object. (It also rebinds `lst`, but to the same object.)
- `f5` prints `[3, 1, 2]`. `lst + [4]` builds a new list, and `lst = ...` rebinds to it; the
  `sort` then mutates only the new list.

**3. The rule.** Calling a function binds the parameter to the **same object** the caller
passed; nothing is copied. If the function mutates that object (methods like `append`/`sort`,
item or slice assignment, `+=` on a list), the caller sees the change. If it assigns a new object
to the parameter name, only the local name moves and the caller is unaffected.

"By reference for lists, by value for ints" is wrong because every object is passed the same
way. Under true pass-by-reference, `f2`'s `lst = sorted(lst)` would change the caller's variable,
and it does not. Ints only look "passed by value" because they are immutable: no operation can
change an int, so `n += 1` must rebind. The difference is mutability, not the way of passing.

**Checklist: your answer should mention**
- [ ] Results: f1 `[1, 2, 3]`, f2 `[3, 1, 2]`, f3 `[3, 1, 2]`, f4 `[3, 1, 2, 4]`, f5 `[3, 1, 2]`
- [ ] ★ For each: mutating the caller's object vs rebinding the local name
- [ ] `+=` on a list extends in place, so f4 changes the caller's list
- [ ] ★ Rule: the parameter is bound to the same object; mutation is seen, rebinding is not
- [ ] "By reference vs by value" is wrong: all objects pass the same way; ints are just immutable

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
