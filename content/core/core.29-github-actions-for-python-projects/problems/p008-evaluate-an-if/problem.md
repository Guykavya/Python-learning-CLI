# Evaluate an `if`

A job or a step can have an `if:` condition; when it is false the step is **skipped** (chapter section 5.1). Write

```python
should_run(expr, ctx, status="success")
```

It evaluates the condition text `expr` and returns `True` or `False` (always a real `bool`). **Do not use `eval()`**: the
text comes from a file somebody else wrote. Write a small tokenizer and parser.

**The language.**

- **Strings** in **single quotes**: `'refs/heads/main'` (no escape rules; a string ends at the next quote).
- **Context values**: dotted names such as `github.ref` or `github.event.number`, looked up in the dict `ctx`
  (nested dicts, as in the chapter). A word is made of letters, digits and the characters `.`, `_` and `-`.
- **Status functions**, called with empty parentheses: `success()` is true when `status == "success"`; `failure()` when
  `status == "failure"`; `cancelled()` when `status == "cancelled"`; `always()` is always true. The status is the
  argument `status` (default `"success"`).
- **Operators**: `==` and `!=` (exact comparison, **case-sensitive** in this model), `&&`, `||`, `!` and
  parentheses.

**Precedence**, from the loosest to the tightest: `||`, then `&&`, then `==` and `!=`, then `!` and parentheses. So
`a || b && c` means `a || (b && c)`, and `!x == y` means `(!x) == y`. Comparison operators of the same level group from
the left. `&&`, `||` and `!` use the truth value of their operands (an empty text is false).

**Errors.** Raise `ValueError` for: an empty expression, an unknown character (for example a single `=`), an
unterminated string, a missing `)` or a stray one, an operator without an operand, two operands in a row, an unknown
function (`foo()`), and a name that is not in the context (a typo must not silently become false).

**Example**

```python
ctx = {"github": {"ref": "refs/heads/main", "event_name": "push"}}
should_run("github.ref == 'refs/heads/main'", ctx)                       # True
should_run("github.ref == 'refs/heads/main' && success()", ctx, "failure")  # False
should_run("failure() || github.event_name == 'push'", ctx)             # True
should_run("!cancelled()", ctx, "failure")                              # True
should_run("!(github.event_name == 'push') || failure()", ctx)          # False
should_run("github.ref = 'x'", ctx)                                      # ValueError
```
