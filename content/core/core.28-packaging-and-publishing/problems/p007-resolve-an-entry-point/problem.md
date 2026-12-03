# Resolve an entry point

`[project.scripts]` turns one line into a command (chapter section 4). `greet = "greetkit.cli:main"` means: make a
command `greet` that imports the module `greetkit.cli` and calls its function `main`. Write the two small functions
of chapter section 4.3.

**`parse_scripts(text)`** takes the text of a `pyproject.toml` and returns a plain `dict` from command name to
specification text, in the order of the file. If there is no `[project]` table, or no `scripts` table inside it, it
returns `{}`. Invalid TOML is not caught (`tomllib.TOMLDecodeError` goes to the caller). Other tables, such as
`[project.gui-scripts]`, are ignored.

**`resolve(spec)`** takes a text `"module:attribute"` and returns the tuple `(module, attribute)`. A specification is
valid only when

- it contains a colon, and the part **before the first colon** is a dotted module path whose every dot-separated part
  is a valid Python identifier (`str.isidentifier()`), so `greetkit.cli` is fine but `greetkit..cli`, `greet kit` and
  an empty module are not, and
- the part **after the first colon** is one valid identifier (so `main` is fine; an empty text, `a.b`, `main [extra]`
  or a second colon are not).

Anything else raises `ValueError` with the text of the specification in the message. `resolve` does **not** import
anything and does not check that the module exists.

**Example**

```python
text = '[project.scripts]\ngreet = "greetkit.cli:main"\nshout = "tools.cli:run"\n'
parse_scripts(text)                  # {'greet': 'greetkit.cli:main', 'shout': 'tools.cli:run'}
resolve("greetkit.cli:main")         # ('greetkit.cli', 'main')
resolve("greetkit.cli")              # ValueError: not a valid entry point: 'greetkit.cli'
```
