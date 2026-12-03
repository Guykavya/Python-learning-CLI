# Fix: read Cargo.toml

`Cargo.toml` is the Rust twin of `pyproject.toml` (chapter section 7), and it is TOML, so `tomllib` reads it.
A teammate wrote `read_deps(text)`, which should return a dictionary `{crate name: version string}` for the
crates the project uses. It has **bugs**. Copy `starter.py` to `solution.py`, run the tests, read the failure
messages, and fix the function.

What it must do:

- Read both `[dependencies]` and `[dev-dependencies]` and merge them into one dictionary (a crate name never
  appears in both in the tests).
- A dependency can be written in two forms:

  ```text
  [dependencies]
  rand = "0.9"                                          # short form: the value is the version
  serde = { version = "1.0", features = ["derive"] }    # table form: the version is inside
  ```

  Both give the version string: `{"rand": "0.9", "serde": "1.0"}`.
- A table-form dependency **without** a `version` key (for example `local = { path = "../local" }`) maps to
  the string `"*"` (any version).
- A file with no dependency section at all gives `{}`.

Only change `read_deps`. There are three separate bugs; each makes at least one test fail with a message that
points at it.
