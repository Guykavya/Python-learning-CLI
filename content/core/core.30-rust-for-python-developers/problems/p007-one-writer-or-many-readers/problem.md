# One writer or many readers

Rust lets a value be borrowed in two ways (chapter section 4.4): any number of **shared** borrows (`&a`,
readers), **or** one **mutable** borrow (`&mut a`, a writer), but never both at the same time for the same
value. A borrow is **alive** from its statement until it ends.

Copy `starter.py` to `solution.py` and write `check_borrows(statements)`. Each statement is a tuple:

| Statement | Rust | Meaning |
|---|---|---|
| `("borrow", "r", "a")` | `let r = &a;` | start a shared borrow `r` of `a` |
| `("borrow_mut", "w", "a")` | `let w = &mut a;` | start a mutable borrow `w` of `a` |
| `("end", "r")` | `r` is not used any more | the borrow `r` stops being alive |

The function returns a list with the **1-based indexes** of the statements that break the rule, in increasing
order (an empty list if none does):

- a `borrow` request breaks the rule while a **mutable** borrow of the same value is alive;
- a `borrow_mut` request breaks the rule while **any** borrow (shared or mutable) of the same value is alive;
- borrows of **different** values never affect each other;
- a statement that breaks the rule has **no effect**: the new borrow is not created, and checking goes on;
- `("end", r)` of a borrow that is unknown or has already ended is ignored.

The value names are plain labels; this problem does not track moves.

**Example**

```python
check_borrows([("borrow", "r1", "a"), ("borrow", "r2", "a"), ("borrow_mut", "w", "a")])   # [3]
check_borrows([("borrow_mut", "w", "a"), ("end", "w"), ("borrow", "r", "a")])             # []
```
