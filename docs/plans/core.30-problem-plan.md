# Problem plan: core.30 Rust for Python developers (15 problems)

Status: WRITTEN and validated (2026-12-03): `./learn validate core.30` gives 15/15 valid. All 15 problems below are done (✓). Deviations: p001 to p015 signatures are those in each problem.md. Elective, goal: connect a Python developer to the Rust world. Function style. Ids `core.30.p001` … `p015`.

Rules for this module:
- Tests are pure Python and offline. They **model** Rust ideas (types, ownership, Option/Result, Cargo, borrow rules) in Python. They never compile Rust or run cargo (R2). The real toolchain appears only in the chapter (real captured output) and in the two LAB problems.
- Rust is **not installed** on the authoring machine yet. The authoring session must ask Kavya before installing it (rustup changes the machine), then capture real output for `rustc --version`, `cargo new`, `cargo run`, one real compiler error (use-after-move), and a maturin build. `uv init --build-backend maturin` exists in uv 0.13.12.
- No invented numbers: any Python-vs-Rust speed comparison is measured in the session and labelled as measured on that machine, or left to the learner (p014).
- Claims about Polars, pydantic-core, uv, Ruff, tokenizers, safetensors: say only what their public repositories show (Rust code with a Python binding); no claims about company strategy.
- Exactly one each of `assessment`: p003 trace, p008 fix, p011 explain, p015 build. LABs have none.
- Python features: up to core.24. Rust syntax is shown in text blocks only (not `python run`).

Chapter outline: 1 Why Rust, and where it sits next to Python · 2 Install with rustup, cargo, hello world · 3 Types, `let`, `mut`, shadowing · 4 Ownership: move, clone, borrow (`&`, `&mut`) · 5 Structs, enums, `match` · 6 `Option` and `Result`, the `?` operator · 7 Cargo.toml, crates and semantic versions · 8 Rust inside Python: PyO3 and maturin with uv · 9 Reading how real projects do it (Polars, pydantic-core) · 10 When a rewrite is worth it (Amdahl) · 11 Common traps · 12 Project: a mini borrow checker · Summary, Checklist, Further reading.

| # | Title | Tier | Kind | Idea / what the tests check | Ch. |
|---|---|---|---|---|---|
| 1 | ✓ Read a Rust signature | drill | code | `parse_signature("fn add(a: i32, b: i32) -> i32")` returns name, `[(param, type)]`, return type (`None` when absent); tests include `&str`, `&mut Vec<i32>`, no params. | 3 |
| 2 | ✓ Fixed-size integers | drill | code | `int_range(type)` for i8..i64, u8..u64; `wrapping_add(a, b, type)` and `checked_add` (None on overflow). Python ints never overflow: that is the point. | 3 |
| 3 | ✓ Trace: moves and clones | drill | trace | Predict the printed state of a given `MiniOwner` simulation (let, move, clone, drop); which names are still valid at each print; exact output verified by running. | 4 |
| 4 | ✓ Option in Python | drill | code | A small `Option` model (`Some`, `Nothing`) with `map`, `and_then`, `unwrap_or`, `unwrap` raising on `Nothing`; tests chain them. | 6 |
| 5 | ✓ Result and the `?` idea | applied | code | `Ok` / `Err` model and `run_steps(steps)` stopping at the first `Err` like `?`; returns the final `Ok` value or the first error. | 6 |
| 6 | ✓ Use after move | applied | code | `check_moves(statements)` over tuples like `("let","a")`, `("move","a","b")`, `("use","a")`, `("clone","a","c")`; returns the line number of the first use-after-move or `None`. Hand-traced tests. | 4 |
| 7 | ✓ One writer or many readers | applied | code | `check_borrows(statements)`: many `&` borrows OR one `&mut` at a time while they are alive; returns violating line numbers. Hand-traced tests. | 4 |
| 8 | ✓ Fix: read Cargo.toml | applied | fix | Buggy `read_deps(text)` (tomllib) misses table-form dependencies (`serde = {version = "1", features = [...]}`), the `[dev-dependencies]` section, and crashes on no dependencies; learner fixes three bugs. | 7 |
| 9 | ✓ Does this version match? | applied | code | `matches(req, version)` for Cargo requirements `^1.2.3`, `1.2.3` (caret by default), `~1.2`, `>=1.0, <2`; 0.x rules as stated in the problem. | 7 |
| 10 | ✓ Python hints to a PyO3 signature | deep | code | `pyo3_signature(name, hints, ret)` turns Python hints into a Rust signature string (`int`→`i64`, `float`→`f64`, `str`→`&str`/`String` as stated, `list[int]`→`Vec<i64>`, `Optional[x]`→`Option<x>`, return wrapped in `PyResult<...>`). | 8 |
| 11 | ✓ Explain: why a bridge, and when | deep | explain | Ownership vs garbage collection, the GIL, what crossing the Python/Rust boundary costs, when a rewrite is not worth it; rubric block at the end of `answer.md`. | 1, 8, 10 |
| 12 | ✓ Is the rewrite worth it? | deep | code | `overall_speedup(fraction, speedup)` (Amdahl) and `worth_it(fraction, speedup, minimum)`; tests include fraction 0 and 1 and infinite speedup. | 10 |
| 13 | ✓ LAB: your first Rust program | applied | LAB | Real: install with rustup, `cargo new`, `cargo run`, then cause and read one real compiler error (use-after-move). Answer = the program and the error's headline in the learner's words. | 2, 4 |
| 14 | ✓ LAB: call Rust from Python | deep | LAB | Real: `uv init --build-backend maturin`, a Rust function exposed with PyO3, call it from Python; time it against pure Python on your machine and record your own numbers. | 8 |
| 15 | ✓ Project: a mini borrow checker | challenge | build | `check_program(text)` parses a tiny language (`let`, `move`, `borrow`, `borrow_mut`, `use`, `end`) and reports errors with line numbers combining the move and borrow rules; tests check each rule and their interaction. | 12 |

Tier mix: drill 4 · applied 6 · deep 4 · challenge 1. Kinds: code 10 (incl. build p015), trace 1, fix 1, explain 1, LAB 2.

Model: Sonnet, medium. Switch to Opus, high for p006, p007 and p015 if their hand-traced tests fail validation twice.
