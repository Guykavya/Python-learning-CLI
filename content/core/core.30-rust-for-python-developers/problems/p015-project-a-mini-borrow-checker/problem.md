# Project: a mini borrow checker

Build the complete checker of chapter section 12: a Python program that reads a program in a **tiny language**
and reports every ownership mistake with its **line number**. Copy `starter.py` to `solution.py` and write

```python
check_program(text)      # -> list of (line_number, code) pairs, in line order
```

Everything you need is in this statement. (Section 12.2 of the chapter shows a first version with moves and shared
borrows; this problem asks for the full rules.)

## The language

One statement per line, words separated by spaces. Blank lines and lines whose first non-space character is `#`
are **skipped**, but they still **count** for line numbers (the first line of `text` is line 1). Names are single
words. **Values** own data; **references** borrow a value.

| Statement | Rust | Effect |
|---|---|---|
| `let a` | `let a = String::from(..);` | new value `a`, owned |
| `move a b` | `let b = a;` | `a` becomes moved; new value `b`, owned |
| `clone a b` | `let b = a.clone();` | new value `b`, owned; `a` unchanged |
| `borrow r a` | `let r = &a;` | new **shared** reference `r` to `a`, live |
| `borrow_mut r a` | `let r = &mut a;` | new **mutable** reference `r` to `a`, live |
| `use x` | `println!("{x}");` | reads `x` (a value or a reference) |
| `end r` | `r` is not used any more | the reference `r` is **ended** (no longer live) |

## The errors

Each is reported as `(line_number, code)`:

| Code | When |
|---|---|
| `unknown-name` | a name that was never created is used (for `borrow r a`, the name `a`; `r` is the new name) |
| `redefined` | a statement creates a name that already exists (value or reference, even ended or moved) |
| `wrong-kind` | `move`, `clone`, `borrow` or `borrow_mut` is given a **reference** as the source, or `end` is given a **value** |
| `use-after-move` | a moved value is moved, cloned, borrowed (either way) or used |
| `move-while-borrowed` | `move a b` while **any** live reference to `a` exists |
| `use-while-mut-borrowed` | `use a` or `clone a b` while a live **mutable** reference to `a` exists |
| `borrow-conflict` | `borrow r a` while a live **mutable** reference to `a` exists; or `borrow_mut r a` while **any** live reference to `a` exists |
| `use-after-end` | `use r` or `end r` on a reference that has already ended |
| `bad-statement` | an unknown first word, or the wrong number of words after it |

## The rules of checking

1. **At most one error per statement:** the first check that fails, in the order of the table above for that
   statement. For `move a b` the order is: `unknown-name` (of `a`), `wrong-kind`, `use-after-move`,
   `move-while-borrowed`, and only then `redefined` (of `b`). `borrow`, `borrow_mut` and `clone` check the same
   first three, then their own conflict code, then `redefined`.
2. **A statement with an error has no effect**: no name is created, nothing is moved, nothing ends. Checking
   goes on with the next line.
3. A `use` of a **value** only checks `unknown-name`, `use-after-move`, then `use-while-mut-borrowed`. A `use`
   of a **reference** checks `unknown-name`, then `use-after-end`. Using a live shared reference is always fine.
4. A reference stays live until `end` ends it. A reference is a name like any other: `redefined` applies to it.
5. The result lists the errors in line order. A correct program gives `[]`.

**Example**

```python
check_program("let a\nborrow r a\nmove a b\nuse r")
# [(3, 'move-while-borrowed')]   r is still alive when a is moved
```
