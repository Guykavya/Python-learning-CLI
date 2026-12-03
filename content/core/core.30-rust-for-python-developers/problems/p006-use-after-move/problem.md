# Use after move

Rust's compiler refuses a program that uses a value after it was moved (error E0382, chapter section 4.1).
You will write the bookkeeping that finds the first such mistake in a list of statements.

Copy `starter.py` to `solution.py` and write `check_moves(statements)`. Each statement is a tuple:

| Statement | Rust | Meaning |
|---|---|---|
| `("let", "a")` | `let a = String::from("..");` | `a` is created and owns a value |
| `("move", "a", "b")` | `let b = a;` | `a` must be valid; then `a` is **moved** and `b` owns the value |
| `("clone", "a", "c")` | `let c = a.clone();` | `a` must be valid and stays valid; `c` owns a new value |
| `("use", "a")` | `println!("{a}");` | `a` must be valid |

A name is **valid** while it owns a value. The function returns the **1-based index** of the **first** statement
that needs a name that is not valid, or `None` if there is no such statement.

- A name that was moved is not valid.
- A name that was never created is **also not valid**: using it is an error at that index.
- A statement that creates a name (`let a`, or the destination of `move` and `clone`) makes that name valid,
  even if the name existed before (a new owner may reuse a name, like shadowing in Rust).
- Stop at the first problem: you do not need to look at later statements.

**Example**

```python
check_moves([("let", "a"), ("move", "a", "b"), ("use", "b"), ("use", "a")])   # 4
check_moves([("let", "a"), ("clone", "a", "b"), ("use", "a"), ("use", "b")]) # None
```
