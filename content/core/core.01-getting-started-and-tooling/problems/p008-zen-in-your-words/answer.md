**1. Errors and guessing.** `"Marks: " + 87` raises
`TypeError: can only concatenate str (not "int") to str`. Python could have
guessed (turn 87 into text, or try to turn "Marks: " into a number), but either
guess could be wrong and the program would continue with a hidden bug. A loud,
immediate error with a line number is easier to fix than a wrong answer found
weeks later. The fix states the intent: `"Marks: " + str(87)` or
`print("Marks:", 87)`.

**2. Readability.** Rewritten:

```python
student_name = "Asha"
marks = 87
```

Rules applied: snake_case variable names; one statement per line (no `;`);
spaces around `=`; descriptive names instead of single letters like `m`.
Code is read far more often than it is written, so these choices save time.

**3. Explicit.** `import platform` followed by `platform.system()` shows where
`system` comes from. Using `os.environ.get("NAME", "default")` states the
default openly instead of relying on hidden behaviour.

**4. import twice.** Printed once. A module's top-level code runs only on its
first import in a process. The second `import this` finds the module already
loaded in `sys.modules` and does nothing.

**Checklist: your answer should mention**
- [ ] ★ `"Marks: " + 87` raises `TypeError` instead of Python guessing a conversion
- [ ] A guess could be wrong and hide a bug; a loud early error is easier to fix
- [ ] PEP 8 rewrite: `student_name = "Asha"` and `marks = 87` on separate lines
- [ ] Two named PEP 8 rules (snake_case, one statement per line, spaces around `=`, clear names)
- [ ] Explicit: `import platform` then `platform.system()` shows where a name comes from
- [ ] ★ Zen printed once: a module runs only on first import, then it is cached in `sys.modules`

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
