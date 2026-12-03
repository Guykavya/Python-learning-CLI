# Chapter 30: Rust for Python developers

You know Python well by now. This chapter is an **elective**: it introduces a second language, **Rust**, from the point of view of someone who already thinks in Python. You will not become a Rust expert in one chapter. The goals are smaller and more useful:

- **read** a small Rust program and know what each line says;
- **understand** the one idea that makes Rust different (ownership), well enough to read a compiler error;
- **call a Rust function from Python** and measure, honestly, whether it helped;
- **decide** when a rewrite in Rust is worth the trouble, and when it is not.

By the end of this chapter you reach three outcomes:

- You can **read small Rust programs and explain a borrow-checker error**.
- You can **expose a Rust function to Python and measure the difference honestly**.
- You can **decide whether a rewrite is worth it** for a given hot spot.

Along the way you will answer these questions:

- Why do so many Python tools (Polars, uv, Ruff, pydantic) have Rust inside?
- What do `let`, `mut` and a type like `u8` or `i64` mean, and what happens when a number gets too big?
- What is **ownership**: what is a *move*, a *clone*, a *borrow*, and why can there be one writer **or** many readers?
- What replaces `None` and exceptions in Rust?
- What is in `Cargo.toml` and `Cargo.lock`, and what do `^1.2.3` and `~1.2` mean?
- How does a Rust function get into Python (PyO3 and maturin), and what does crossing the boundary cost?
- How much faster does the whole program get when you speed up only part of it?

Prerequisites: core.24 (CPython internals: reference counting, the GIL) and core.25 (uv). You do **not** need to know any Rust, C or C++.

## How to use this chapter

- Type the Rust code yourself. Rust is picky, and the compiler's complaints are the teacher: **read every error message in full**.
- **Rust code in this chapter is shown in `rust` blocks, and its real output in `text` blocks directly under it.** The code in each block is the exact file we compiled, and the output under it was captured by really running it (with `cargo run`) on **Rust 1.100.1** (edition 2024) on Linux. The Python blocks were run by the chapter tools like in every other chapter.
- Machine-specific values are labelled: **paths** (shown as `/home/you/lab/...`), **timings**, **version numbers** (crates and compilers change every few weeks), and the **thread number** in a panic message.
- Compiler error messages are **long and they change between versions**. The part you must learn to read is the *first line* (the error code and the headline) and the *labels* on the code. The extra `help:` text is a bonus.
- Where a block says "Predict the output", decide first, then open the hidden answer.
- Rust syntax is **not** run by the chapter tools. The tests of this module's problems **model** the ideas in Python (ownership, `Option`, version rules) and never compile Rust. The real compiler appears here in the chapter and in two lab problems.
- What this chapter does **not** cover: generics, traits, lifetimes, closures, iterators, threads, `async`, `unsafe`. They are the next chapters of any Rust book; section 11 points to them.

## Table of contents

1. [Why Rust, and where it sits next to Python](#1-why-rust-and-where-it-sits-next-to-python)
2. [Install with rustup, cargo, hello world](#2-install-with-rustup-cargo-hello-world)
3. [Types, let, mut, shadowing](#3-types-let-mut-shadowing)
4. [Ownership: move, clone, borrow](#4-ownership-move-clone-borrow)
5. [Structs, enums, match](#5-structs-enums-match)
6. [Option and Result, and the ? operator](#6-option-and-result-and-the--operator)
7. [Cargo.toml, crates and semantic versions](#7-cargotoml-crates-and-semantic-versions)
8. [Rust inside Python: PyO3 and maturin with uv](#8-rust-inside-python-pyo3-and-maturin-with-uv)
9. [How real projects do it](#9-how-real-projects-do-it)
10. [When a rewrite is worth it](#10-when-a-rewrite-is-worth-it)
11. [Common traps](#11-common-traps)
12. [Project: a mini borrow checker](#12-project-a-mini-borrow-checker)
13. [Summary](#summary)

## 1. Why Rust, and where it sits next to Python

### 1.1 What Rust is

**Rust** is a compiled, statically typed language. You write source code, the **compiler** (`rustc`) turns it into a machine-code program, and you run that program. There is no interpreter and no garbage collector in the finished program. Python is the opposite on each point:

| | Python | Rust |
|---|---|---|
| Runs by | an interpreter reads your code while it runs | a compiler translates it **before** it runs |
| Types | checked while running (hints are optional, core.16) | checked **before running**, always |
| Memory | reference counting plus a cycle collector (core.24) | **ownership**: the compiler decides when to free |
| Errors | exceptions | values: `Result` and `Option` |
| Speed | convenient, slower | close to C |
| Mistakes you find | when the line runs | **when you compile** |

The last row is the whole deal. In Python you write code quickly and find many mistakes by running it. In Rust you spend more time satisfying the compiler, and once it says yes, a large family of bugs is **gone**: use of a freed value, two parts of a program writing the same data at once, forgetting that a value may be missing. The compiler is a strict colleague that reads every line before you run it.

### 1.2 The words you already know, in Rust

| Python idea | Rust idea |
|---|---|
| `list` | `Vec<T>` (a growable vector of one type) |
| `dict` | `HashMap<K, V>` |
| `None` / "may be missing" | `Option<T>`: either `Some(x)` or `None` |
| `raise` / `try` | `Result<T, E>`: either `Ok(x)` or `Err(e)` |
| `class` with methods | `struct` plus an `impl` block |
| a class hierarchy or duck typing | `trait` (not covered here) |
| `import` | `use`, with **crates** from crates.io |
| PyPI | crates.io |
| `pyproject.toml` | `Cargo.toml` |
| `uv.lock` | `Cargo.lock` |
| `uv` or `pip` | `cargo` |
| the virtual environment | none: `cargo` builds into a `target/` folder |

### 1.3 Where it fits

You will meet Rust as a Python developer in three ways:

1. **Tools written in Rust that you install like any program.** `uv` (core.25) and `Ruff` (a fast linter) are Rust programs, shipped so that you can install them with `pip` or `uv`.
2. **Python libraries with a Rust core.** Polars (da.14), `pydantic-core` (the validation engine inside pydantic), Hugging Face `tokenizers` and `safetensors`: the public source repositories of these projects contain Rust code with a Python wrapper. You write Python; the heavy loop runs in Rust.
3. **Your own hot spots.** You profile a program (core.20), find one loop that dominates, and write that one function in Rust. Section 8 builds exactly that, and section 10 tells you when it is **not** worth doing.

Rust is not "Python but fast". It is a different way to think about **who owns each value**. That is why most of this chapter is about ownership.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw two pipelines side by side. Left, 'Python': source file -> interpreter (runs line by line, finds errors while running) -> result. Right, 'Rust': source file -> compiler (checks every line, finds errors before running) -> a separate program file -> result. Mark the error-finding step in red in both, and place it at the START of the right pipeline and in the MIDDLE of the left one. Add a small box under the right pipeline: 'ownership and types checked here'."

## 2. Install with rustup, cargo, hello world

### 2.1 Install

Rust is installed with **rustup**, the official installer and version manager, in the same spirit as uv for Python. The installer puts the compiler `rustc`, the build tool and package manager `cargo`, and rustup itself into your home folder (`~/.cargo` and `~/.rustup`), and adds `~/.cargo/bin` to the `PATH` through your shell profile.

On Linux and macOS the official instruction is a one-line script from the Rust website (rust-lang.org, "Install"). **Read the script before you run it** (open the URL in a browser); the same advice as for the uv installer in core.25. On Windows you download `rustup-init.exe` from the same site; Windows also needs the C++ build tools, and the installer tells you what to do. We do not copy the current commands here because they change: open the page.

After installing, **open a new terminal** (the profile change applies to new shells) and check:

```bash
rustc --version
cargo --version
```

```text
rustc 1.100.1 (20ddd0171 2026-11-25)
cargo 1.100.1 (3acc79c0c 2026-11-05)
```

(Machine-specific: the version numbers. Yours will be newer. If the shell says `command not found`, `~/.cargo/bin` is not on your `PATH`: open a new terminal, or check the profile line that rustup added.)

### 2.2 A first project with cargo

`cargo new` makes a project, the way `uv init` does:

```bash
cargo new hello
cd hello
ls -a
```

```text
    Creating binary (application) `hello` package
note: see more `Cargo.toml` keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html
.
..
.git
.gitignore
Cargo.toml
src
```

You get a git repository, a `.gitignore` (it lists `/target`), `Cargo.toml` (the project file, section 7) and a `src` folder with one file, `src/main.rs`:

```rust
fn main() {
    println!("Hello, world!");
}
```

`fn main()` is the entry point: the program starts here. `println!` is a **macro** (the `!` tells you), a bit like `print`. Run it:

```bash
cargo run
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.06s
     Running `target/debug/hello`
Hello, world!
```

(Machine-specific: the path and the build time.) `cargo run` did two things: **compiled** the program (`Compiling`) into `target/debug/hello`, and **ran** it. The second time you run it, the compile step is skipped if nothing changed. The commands you will use all the time:

| Command | What it does |
|---|---|
| `cargo run` | compile (if needed) and run |
| `cargo check` | only check that the code compiles: faster, no program made |
| `cargo build --release` | compile with optimisations into `target/release/` |
| `cargo test` | run the tests |

The folder `target/` holds build products. It is large and rebuildable, like `.venv`, and so it is in `.gitignore`.

### 2.3 Debug and release

`cargo build` and `cargo run` make a **debug** build by default: it compiles fast and runs slowly, with extra checks (section 3.3 shows one). `cargo build --release` makes an **optimised** build: it compiles slower and runs much faster. When you compare speed with Python (section 8), always use a release build, or the comparison means nothing.

## 3. Types, let, mut, shadowing

### 3.1 A tour in one program

```rust
fn main() {
    let x = 5;               // immutable, type i32 inferred
    let mut count = 0;       // mutable
    count += 1;
    let price: f64 = 12.5;   // the type written out
    let name = "Asha";       // a string slice, &str
    let ok = true;
    let x = x * 2;           // shadowing: a NEW variable that reuses the name
    let big: u8 = 255;
    println!("{x} {count} {price} {name} {ok} {big}");
    let t = (1, "two", 3.0); // a tuple
    println!("{} {} {}", t.0, t.1, t.2);
    let a = [10, 20, 30];    // an array: fixed length
    println!("{} {}", a.len(), a[1]);
}
```

```text
10 1 12.5 Asha true 255
1 two 3
3 20
```

Read it line by line, and compare with Python:

- `let x = 5;` creates a variable. A **semicolon** ends a statement. Rust worked out that `x` is an `i32` (a 32-bit integer) from the value: this is **type inference**.
- Variables are **immutable by default**. To change one, write `let mut`. (Python has no such rule; Rust makes you say *"this one changes"*.)
- `let price: f64 = 12.5;` writes the type out after a colon. `f64` is a 64-bit float, the same as Python's `float`.
- `"Asha"` is a `&str`, a string slice (a borrowed piece of text; section 4 explains the `&`). `String::from("...")` makes an owned, growable string.
- `let x = x * 2;` is **shadowing**: a brand-new variable that reuses the name. The old `x` is not changed; it is hidden. It is not the same as `mut`: shadowing may even change the type.
- A **tuple** `(1, "two", 3.0)` holds mixed types and is read with `t.0`, `t.1`. An **array** `[10, 20, 30]` has a **fixed** length known at compile time; a `Vec` grows.
- `{x}` inside `println!` is like an f-string. `{:?}` prints a debug form of a value.

What if you change an immutable variable?

```rust
fn main() {
    let x = 5;
    println!("{x}");
    x = 6;
    println!("{x}");
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
error[E0384]: cannot assign twice to immutable variable `x`
 --> src/main.rs:4:5
  |
2 |     let x = 5;
  |         - first assignment to `x`
3 |     println!("{x}");
4 |     x = 6;
  |     ^^^^^ cannot assign twice to immutable variable
  |
help: consider making this binding mutable
  |
2 |     let mut x = 5;
  |         +++

For more information about this error, try `rustc --explain E0384`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

(Machine-specific: the path.) Read the error the way a Rust programmer does. First line: the **error code** `E0384` and the headline "cannot assign twice to immutable variable". Then the code with **labels**: line 2 says "first assignment", line 4 says "cannot assign twice". Then a **help**: make the binding mutable, with the exact text to add (`mut`). You can look up any code with `rustc --explain E0384`.

### 3.2 The number types

Python has one integer type with no limit. Rust has many, each with a **fixed width**:

| Type | Bits | Range |
|---|---|---|
| `i8`, `i16`, `i32`, `i64` | 8, 16, 32, 64 | from `-2^(n-1)` to `2^(n-1) - 1` (signed) |
| `u8`, `u16`, `u32`, `u64` | 8, 16, 32, 64 | from `0` to `2^n - 1` (unsigned) |
| `usize` | the machine's word (64 on a 64-bit PC) | used for lengths and indexes |
| `f32`, `f64` | 32, 64 | decimals |
| `bool`, `char` | | `true` or `false`; one Unicode character |

For `i8` that means -128 to 127, for `u8` 0 to 255. You can check the formula in Python:

```python run
for bits in (8, 16, 32, 64):
    signed = (-(2 ** (bits - 1)), 2 ** (bits - 1) - 1)
    unsigned = (0, 2 ** bits - 1)
    print(f"{bits:2d} bits: signed {signed[0]} .. {signed[1]}   unsigned {unsigned[0]} .. {unsigned[1]}")
```
```text
 8 bits: signed -128 .. 127   unsigned 0 .. 255
16 bits: signed -32768 .. 32767   unsigned 0 .. 65535
32 bits: signed -2147483648 .. 2147483647   unsigned 0 .. 4294967295
64 bits: signed -9223372036854775808 .. 9223372036854775807   unsigned 0 .. 18446744073709551615
```

A Python `int` that goes past these ranges just becomes bigger. A Rust `u8` **cannot**. So what happens at `250 + 10`? Rust gives you **four explicit choices**:

```rust
fn main() {
    let a: u8 = 250;
    println!("{:?}", a.checked_add(10));
    println!("{:?}", a.checked_add(5));
    println!("{}", a.wrapping_add(10));
    println!("{} {}", i8::MIN, i8::MAX);
    println!("{}", u64::MAX);
}
```

```text
None
Some(255)
4
-128 127
18446744073709551615
```

`checked_add` returns an `Option`: `None` when the answer does not fit, `Some(value)` when it does (so 250 + 5 is `Some(255)`, the largest `u8`). `wrapping_add` wraps around like a clock: 250 + 10 is 260, and 260 - 256 is `4`. (There are also `saturating_add`, which stops at the maximum, and `overflowing_add`, which gives both the wrapped value and a flag.) You choose **in the code** what an overflow means.

And with a plain `+`? In a **debug** build, an overflow is a **panic**, the Rust word for a crash with a message:

```rust
fn main() {
    let a: u8 = std::env::args().count() as u8 + 249;
    println!("a = {a}");
    let c = a + 10;
    println!("c = {c}");
}
```

```text
a = 250

thread 'main' (31654) panicked at src/main.rs:4:13:
attempt to add with overflow
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

(Machine-specific: the thread number in the panic line.) The program printed `a = 250` and then stopped at the `+`, with a message that names the line. In a **release** build, overflow checks are off by default and the addition silently **wraps**: another reason to be careful when you compare debug and release.

Python models the same wrap-around with arithmetic:

```python run
def wrap_i8(n):
    """What an i8 holds after wrapping: -128..127."""
    return (n + 128) % 256 - 128

print(2 ** 64 + 1)          # Python: no limit, no overflow
print(wrap_i8(127 + 1))     # an i8 at its maximum plus one
print(wrap_i8(-128 - 1))    # an i8 at its minimum minus one
print(wrap_i8(100))         # in range: unchanged
```
```text
18446744073709551617
-128
127
100
```

> **Predict the output.** In Rust, `let a: u8 = 200; a.checked_add(100)` gives what? And `a.wrapping_add(100)`?

<details><summary>Answer</summary>

`checked_add` gives `None`: 200 + 100 = 300, which is more than 255. `wrapping_add` gives `44`: 300 - 256 = 44.

</details>

### 3.3 Reading a function signature

Functions declare the type of every parameter and of the result. The shape is `fn name(param: Type, ...) -> ReturnType`, and a function without `->` returns nothing:

```rust
fn add(a: i32, b: i32) -> i32 { a + b }
fn greet(name: &str) { println!("hi {name}"); }
fn push_one(v: &mut Vec<i32>) { v.push(1); }
fn first(v: &Vec<i32>) -> Option<i32> { v.first().copied() }
```

| Signature | Read it as |
|---|---|
| `fn add(a: i32, b: i32) -> i32` | takes two 32-bit integers, returns one |
| `fn greet(name: &str)` | takes a **borrowed** text, returns nothing |
| `fn push_one(v: &mut Vec<i32>)` | takes a **mutable borrow** of a vector of `i32` |
| `fn first(v: &Vec<i32>) -> Option<i32>` | borrows a vector, returns an `i32` **or nothing** |

Notice the last expression of `add`: `a + b` has **no semicolon and no `return`**. In Rust the last expression of a block is its value. A semicolon turns an expression into a statement that gives nothing. The `&` and `&mut` in the parameters are the topic of the next section.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a horizontal strip of 256 cells for a u8, numbered 0 to 255 around a clock face (a circle). Put a pointer at 250 and show three arrows for adding 10: 'wrapping_add' lands on 4 after passing 255 and 0; 'checked_add' stops with a red 'None'; plain '+' in a debug build shows a red 'panic: attempt to add with overflow'. Beside it draw a Python int as an endless ruler labelled 'no limit'."

## 4. Ownership: move, clone, borrow

This is the big idea. Take your time.

### 4.1 The rule, and why it exists

Every value in a Rust program has **exactly one owner**: one variable that is responsible for it. When the owner goes out of scope, the value is **freed** (Rust calls it *dropped*). That is all the memory management there is: no garbage collector, no `free` call, no reference counting by default.

The consequence is a rule that feels strange in Python: **assigning a value to another variable moves it**.

```rust
fn main() {
    let a = String::from("hello");
    let b = a;
    println!("{a}");
    println!("{b}");
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
error[E0382]: borrow of moved value: `a`
 --> src/main.rs:4:16
  |
2 |     let a = String::from("hello");
  |         - move occurs because `a` has type `String`, which does not implement the `Copy` trait
3 |     let b = a;
  |             - value moved here
4 |     println!("{a}");
  |                ^ value borrowed here after move
  |
help: consider cloning the value if the performance cost is acceptable
  |
3 |     let b = a.clone();
  |              ++++++++

For more information about this error, try `rustc --explain E0382`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

Read it. `let b = a;` **moved** the string from `a` to `b`. After that, `a` is empty and may not be used: the label on line 4 says "value borrowed here after move". The first note says why: `String` "does not implement the `Copy` trait". In Python `b = a` makes two names for one object; in Rust, for owned data like a `String` or a `Vec`, it moves the **ownership**. Two owners would mean two places that think they must free it. One owner makes that impossible.

Small, simple types are different. An integer is cheap, so assigning it **copies** it, and both variables stay valid. These types implement `Copy`: integers, floats, `bool`, `char`.

If you really want two independent strings, you **clone**: make a full copy.

```rust
fn main() {
    let a = String::from("hello");
    let b = a.clone();
    println!("{a} {b}");
    let n = 5;
    let m = n;
    println!("{n} {m}");
}
```

```text
hello hello
5 5
```

`a.clone()` copies the text into a new string owned by `b`; `a` stays valid. The integer assignment `let m = n` copied without any `clone`. A clone can be costly for big data, so Rust makes you write it.

### 4.2 Moving into a function

Passing a value to a function is also an assignment. It moves:

```rust
fn consume(s: String) -> usize {
    s.len()
}

fn main() {
    let a = String::from("hello");
    let n = consume(a);
    println!("{n} {a}");
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
error[E0382]: borrow of moved value: `a`
 --> src/main.rs:8:20
  |
6 |     let a = String::from("hello");
  |         - move occurs because `a` has type `String`, which does not implement the `Copy` trait
7 |     let n = consume(a);
  |                     - value moved here
8 |     println!("{n} {a}");
  |                    ^ value borrowed here after move
  |
note: consider changing this parameter type in function `consume` to borrow instead if owning the value isn't necessary
 --> src/main.rs:1:15
  |
1 | fn consume(s: String) -> usize {
  |    -------    ^^^^^^ this parameter takes ownership of the value
  |    |
  |    in this function
help: consider cloning the value if the performance cost is acceptable
  |
7 |     let n = consume(a.clone());
  |                      ++++++++

For more information about this error, try `rustc --explain E0382`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

(Machine-specific: the path.) The note points at the parameter: `s: String` "takes ownership of the value". After `consume(a)` the function owns the string and frees it when it ends, so `main` may not use `a` any more. The help gives two ways out: **clone** (`consume(a.clone())`), or better, **borrow** instead of moving, which is the next topic.

### 4.3 A Python model: MiniOwner

You can model "who owns what" in Python in a few lines. The class below tracks, for each name, whether it still owns its value. We will reuse the idea in the problems and in the project of section 12.

```python run
class MiniOwner:
    """A tiny model of Rust ownership: each name owns a value, or has lost it."""

    def __init__(self):
        self.names = {}                       # name -> "owned" | "moved" | "dropped"

    def _need_owned(self, name):
        if self.names.get(name) != "owned":
            raise ValueError(f"use of moved or dropped value: {name}")

    def let(self, name):
        self.names[name] = "owned"

    def move(self, src, dst):                 # let dst = src;
        self._need_owned(src)
        self.names[src] = "moved"
        self.names[dst] = "owned"

    def clone(self, src, dst):                # let dst = src.clone();
        self._need_owned(src)
        self.names[dst] = "owned"

    def drop(self, name):                     # the owner goes out of scope
        self._need_owned(name)
        self.names[name] = "dropped"

    def show(self):
        valid = sorted(n for n, s in self.names.items() if s == "owned")
        gone = sorted(n for n, s in self.names.items() if s != "owned")
        print("valid:", valid, " gone:", gone)

m = MiniOwner()
m.let("a")
m.show()
m.move("a", "b")
m.show()
m.clone("b", "c")
m.show()
m.drop("b")
m.show()
try:
    m.move("a", "d")
except ValueError as exc:
    print("error:", exc)
```
```text
valid: ['a']  gone: []
valid: ['b']  gone: ['a']
valid: ['b', 'c']  gone: ['a']
valid: ['c']  gone: ['a', 'b']
error: use of moved or dropped value: a
```

Follow the story. `let a`; then `a` moves to `b` (so `a` is **gone** and `b` valid); `b` is cloned into `c` (both valid); `b` is dropped (gone); and finally an attempt to move `a` again fails, exactly like the compiler's E0382. A class like this is a **model**: it does the bookkeeping that the Rust compiler does at compile time.

> **Predict the output.** Starting from a fresh `MiniOwner`: `let("x")`, `clone("x", "y")`, `move("x", "z")`, `show()`. What does `show()` print? Which names are valid?

<details><summary>Answer</summary>

`valid: ['y', 'z']  gone: ['x']`. The clone made `y` an independent owner, and the move then handed `x`'s value to `z`, leaving `x` gone. Both `y` and `z` are valid owners of two different values.

</details>

### 4.4 Borrowing: `&` and `&mut`

Moving everything around would be tiring. Usually a function only needs to **look at** a value, or to **change it for a moment**, and then give it back. That is a **borrow**: you pass a **reference**, and the owner stays the owner.

- `&a` is a **shared (read-only) borrow**: many may exist at the same time.
- `&mut a` is a **mutable borrow**: the borrower may change the value, and there may be **only one**.

```rust
fn length(s: &String) -> usize {
    s.len()
}

fn shout(s: &mut String) {
    s.push_str("!");
}

fn main() {
    let mut a = String::from("hello");
    println!("{}", length(&a));
    shout(&mut a);
    println!("{a}");
    let r1 = &a;
    let r2 = &a;
    println!("{r1} {r2}");
}
```

```text
5
hello!
hello! hello!
```

`length(&a)` lends the string read-only; `a` is still ours after the call. `shout(&mut a)` lends it for changing (so `a` had to be declared `mut`). Two shared borrows `r1` and `r2` coexist peacefully.

The rule behind the compiler's errors, in one sentence:

> **At any moment you may have either many shared borrows, or exactly one mutable borrow, but not both.**

This is the rule of **readers and a writer**. Many readers can read the same page at the same time. A writer needs the page to themselves, or the readers would see half-written data. In other languages this is a bug you find with a debugger; in Rust it is a compile error.

```rust
fn main() {
    let mut a = String::from("hello");
    let r1 = &a;
    let r2 = &mut a;
    r2.push('!');
    println!("{r1}");
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
error[E0502]: cannot borrow `a` as mutable because it is also borrowed as immutable
 --> src/main.rs:4:14
  |
3 |     let r1 = &a;
  |              -- immutable borrow occurs here
4 |     let r2 = &mut a;
  |              ^^^^^^ mutable borrow occurs here
5 |     r2.push('!');
6 |     println!("{r1}");
  |                -- immutable borrow later used here

For more information about this error, try `rustc --explain E0502`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

The three labels tell the whole story in order: a shared borrow `r1` is taken (line 3); a mutable borrow is requested while `r1` is still alive (line 4); and `r1` is **used later** (line 6), which is what keeps it alive. Without the `println!` that uses `r1`, this program would compile: a borrow lasts only **until its last use**, not until the end of the block.

Two mutable borrows at once are also an error:

```rust
fn main() {
    let mut a = String::from("hello");
    let r1 = &mut a;
    let r2 = &mut a;
    r1.push('!');
    r2.push('?');
    println!("{a}");
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
error[E0499]: cannot borrow `a` as mutable more than once at a time
 --> src/main.rs:4:14
  |
3 |     let r1 = &mut a;
  |              ------ first mutable borrow occurs here
4 |     let r2 = &mut a;
  |              ^^^^^^ second mutable borrow occurs here
5 |     r1.push('!');
  |     -- first borrow later used here

For more information about this error, try `rustc --explain E0499`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

And the classic: changing a vector while looping over it, which in Python quietly gives odd results or loops forever:

```rust
fn main() {
    let mut v = vec![1, 2, 3];
    for x in &v {
        v.push(*x);
    }
    println!("{:?}", v);
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable
 --> src/main.rs:4:9
  |
3 |       for x in &v {
  |       -        --
  |       |        |
  |       |        immutable borrow occurs here
  |  _____|        immutable borrow later used here
  | |
4 | |         v.push(*x);
  | |         ^^^^^^^^^^ mutable borrow occurs here
5 | |     }
  | |_____- this for loop borrows `v` immutably, preventing mutation within its body
  |
  = help: consider using an index-based loop instead, or collecting modifications into a separate collection

For more information about this error, try `rustc --explain E0502`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

The `for` loop holds a shared borrow of `v` for the whole loop, so the `push` inside it (a mutable use) is refused. The compiler turned a classic runtime bug into a compile-time message that points at both lines.

### 4.5 The rules as a small Python model

A borrow checker is, at heart, a bookkeeping device: for each value, count the live shared borrows and the live mutable borrows.

```python run
def can_borrow(kind, shared, mutable):
    """May a new borrow of this kind start, given how many are alive?"""
    if kind == "shared":
        return mutable == 0                  # readers are fine unless a writer is active
    if kind == "mutable":
        return shared == 0 and mutable == 0  # a writer needs the value to itself
    raise ValueError(kind)

for shared, mutable in [(0, 0), (2, 0), (0, 1), (1, 1)]:
    print(f"alive: {shared} shared, {mutable} mutable ->",
          "shared ok:", can_borrow("shared", shared, mutable),
          "| mutable ok:", can_borrow("mutable", shared, mutable))
```
```text
alive: 0 shared, 0 mutable -> shared ok: True | mutable ok: True
alive: 2 shared, 0 mutable -> shared ok: True | mutable ok: False
alive: 0 shared, 1 mutable -> shared ok: False | mutable ok: False
alive: 1 shared, 1 mutable -> shared ok: False | mutable ok: False
```

(The last row, one shared and one mutable alive together, can never happen in a checked program: it is exactly what the rule forbids.) Section 12 builds a whole checker around this idea, with `end` marking where a borrow stops being used.

> **Try it.** Which of these compile? (a) two `&a` borrows, then using both; (b) `&a` then `&mut a` where the shared one is never used again; (c) `&mut a` then `&a` while the mutable one is used afterwards; (d) one `&mut a`, used once.

<details><summary>Answer</summary>

(a) **compiles**: many readers. (b) **compiles**: the shared borrow has ended after its last use, so the mutable one starts with no one else alive (this is the "borrow lasts until its last use" rule). (c) **error**: a shared borrow is requested while the mutable one is still going to be used. (d) **compiles**: a single writer.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Animate Rust ownership with a box labelled 'String hello' and name tags. Scene 1: tag 'a' attached; 'let b = a' moves the tag: tag a turns grey and crossed out, tag b attached. Scene 2: 'a.clone()' makes a second box with its own tag. Scene 3: a library page (the value) with many reader eyes (&) allowed at once; when one pen (&mut) appears, all eyes must leave first. Show the compiler's red message 'cannot borrow as mutable because it is also borrowed as immutable' when a pen and an eye are both present."

## 5. Structs, enums, match

### 5.1 Structs and methods

A `struct` groups named fields, like a very small class with no inheritance. Methods go in an `impl` block, and `&self` means "borrow myself, read-only":

```rust
#[derive(Debug)]
struct Order {
    id: u32,
    country: String,
    price: f64,
}

impl Order {
    fn total(&self, qty: u32) -> f64 {
        self.price * qty as f64
    }
}

#[derive(Debug)]
enum Shape {
    Circle(f64),
    Rect { w: f64, h: f64 },
    Empty,
}

fn area(s: &Shape) -> f64 {
    match s {
        Shape::Circle(r) => 3.14159 * r * r,
        Shape::Rect { w, h } => w * h,
        Shape::Empty => 0.0,
    }
}

fn main() {
    let o = Order { id: 7, country: String::from("DE"), price: 12.5 };
    println!("{:?}", o);
    println!("{} {} {}", o.id, o.country, o.total(3));
    let shapes = vec![Shape::Circle(1.0), Shape::Rect { w: 2.0, h: 3.0 }, Shape::Empty];
    for s in &shapes {
        println!("{:?} -> {}", s, area(s));
    }
}
```

```text
Order { id: 7, country: "DE", price: 12.5 }
7 DE 37.5
Circle(1.0) -> 3.14159
Rect { w: 2.0, h: 3.0 } -> 6
Empty -> 0
```

Walk through it:

- `#[derive(Debug)]` asks the compiler to write the code that lets `{:?}` print the value: the quick equivalent of Python's automatic `__repr__`.
- `Order { id: 7, country: String::from("DE"), price: 12.5 }` builds one. No `__init__`: you give every field.
- `fn total(&self, qty: u32) -> f64` is a method; `o.total(3)` calls it. `qty as f64` converts an integer to a float **explicitly**: Rust never converts number types behind your back, so `self.price * qty` would be an error.
- The float `6.0` printed as `6` by `{}`, and `3.14159` stayed. The debug form `{:?}` shows `6.0`. Both are correct; they are two different ways of showing a number.

### 5.2 Enums that carry data

A Rust **enum** is more than a list of names. Each **variant** may hold different data:

```rust
enum Shape {
    Circle(f64),
    Rect { w: f64, h: f64 },
    Empty,
}
```

A `Shape` is exactly one of these three, and it carries whatever its variant needs. Python's nearest relatives are a union of dataclasses, or `enum.Enum` plus extra fields. The usual way to **use** such a value is `match`.

### 5.3 match must be complete

`match` compares a value against patterns, like a very strong `if / elif` chain that also takes the value apart (`Shape::Rect { w, h }` gives you `w` and `h`). Its special rule: **every case must be covered**. What if we forget `Empty`?

```rust
enum Shape {
    Circle(f64),
    Rect { w: f64, h: f64 },
    Empty,
}

fn area(s: &Shape) -> f64 {
    match s {
        Shape::Circle(r) => 3.14159 * r * r,
        Shape::Rect { w, h } => w * h,
    }
}

fn main() {
    println!("{}", area(&Shape::Empty));
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
error[E0004]: non-exhaustive patterns: `&Shape::Empty` not covered
  --> src/main.rs:8:11
   |
 8 |     match s {
   |           ^ pattern `&Shape::Empty` not covered
   |
note: `Shape` defined here
  --> src/main.rs:1:6
   |
 1 | enum Shape {
   |      ^^^^^
...
 4 |     Empty,
   |     ----- not covered
   = note: the matched value is of type `&Shape`
help: ensure that all possible cases are being handled by adding a match arm with a wildcard pattern or an explicit pattern as shown
   |
10 ~         Shape::Rect { w, h } => w * h,
11 ~         &Shape::Empty => todo!(),
   |

For more information about this error, try `rustc --explain E0004`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

(Machine-specific: the path.) E0004, "non-exhaustive patterns": the compiler lists the case that is **not covered** (`&Shape::Empty`), points at the enum definition where it is declared, and suggests a fix. This is one of the best features of the language: when you **add a variant** to an enum later, every `match` in the program that forgets it stops compiling, so you cannot forget to handle the new case. In Python, the same mistake is an `elif` chain that quietly falls through.

> **Try it.** You add a fourth variant `Triangle { base: f64, height: f64 }` to `Shape`. What does the compiler do to the `area` function from the example, and what must you add?

<details><summary>Answer</summary>

The compiler refuses to compile `area` (error E0004, non-exhaustive patterns: `Shape::Triangle { .. }` not covered). You add an arm such as `Shape::Triangle { base, height } => 0.5 * base * height`. The error list is, in effect, a **to-do list** of every place that must learn about the new variant.

</details>

## 6. Option and Result, and the ? operator

### 6.1 No null: Option

In Python, "no value" is `None`, and nothing stops you from calling a method on it: you find out with an `AttributeError`, at run time, maybe in production. Rust has **no null**. A value that may be missing has the type `Option<T>`, which is an enum with two variants: `Some(value)` or `None`. To use the value, you must **handle** both cases:

```rust
use std::num::ParseIntError;

fn first_even(v: &[i32]) -> Option<i32> {
    for &x in v {
        if x % 2 == 0 {
            return Some(x);
        }
    }
    None
}

fn parse_and_double(s: &str) -> Result<i32, ParseIntError> {
    let n: i32 = s.trim().parse()?;
    Ok(n * 2)
}

fn main() {
    println!("{:?}", first_even(&[1, 3, 4, 6]));
    println!("{:?}", first_even(&[1, 3]));
    match first_even(&[1, 3]) {
        Some(x) => println!("found {x}"),
        None => println!("no even number"),
    }
    println!("{}", first_even(&[1, 3]).unwrap_or(-1));
    println!("{:?}", parse_and_double(" 21 "));
    println!("{:?}", parse_and_double("abc"));
    println!("{:?}", parse_and_double("").map_err(|e| e.to_string()));
}
```

```text
Some(4)
None
no even number
-1
Ok(42)
Err(ParseIntError { kind: InvalidDigit })
Err("cannot parse integer from empty string")
```

Read the first four lines. `first_even` returns `Option<i32>`: `Some(4)` when it finds an even number, `None` when it does not. You can take the answer apart with `match` (the two arms are the two cases) or with a helper such as `unwrap_or(-1)`, which means "the value, or this default". The type forces the caller to think about the missing case, because **you cannot use an `Option<i32>` as if it were an `i32`**:

```rust
fn main() {
    let v: Vec<i32> = vec![1, 2, 3];
    let x: Option<&i32> = v.get(10);
    println!("{}", x + 1);
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
error[E0369]: cannot add `{integer}` to `Option<&i32>`
 --> src/main.rs:4:22
  |
4 |     println!("{}", x + 1);
  |                    - ^ - {integer}
  |                    |
  |                    Option<&i32>
  |
note: `Option<&i32>` does not implement `Add<{integer}>`
 --> /rustc/20ddd01716a87c0fcf06ae4752d85a4abc15bcdf/library/core/src/option.rs:598:0
  |
  = note: `Option<&i32>` is defined in another crate

For more information about this error, try `rustc --explain E0369`.
error: could not compile `hello` (bin "hello") due to 1 previous error
```

(Machine-specific: the path.) E0369: "cannot add `{integer}` to `Option<&i32>`". The compiler has just prevented the Rust version of `None + 1`.

There is an escape hatch, `unwrap()`: "I am sure it is `Some`; crash if not":

```rust
fn main() {
    let v: Vec<i32> = vec![1, 2, 3];
    let x = v.get(10).unwrap();
    println!("{x}");
}
```

```text
   Compiling hello v0.1.0 (/home/you/lab/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.07s
     Running `target/debug/hello`

thread 'main' (32110) panicked at src/main.rs:3:23:
called `Option::unwrap()` on a `None` value
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

(Machine-specific: the path, the build time and the thread number.) `v.get(10)` returned `None` for a vector of three, and `unwrap()` turned it into a **panic**, a crash with the line number. Panics are for bugs, not for expected situations. In real code you handle the `None`, or you let the caller handle it (next part). Beginners who write `unwrap()` everywhere have only moved the `None` problem back to run time.

### 6.2 Errors as values: Result

Python signals failure with an **exception** that can fly through many function calls. Rust signals it with a **value**: `Result<T, E>` is either `Ok(value)` or `Err(error)`. In the example above, `parse_and_double` returns `Result<i32, ParseIntError>`:

- `" 21 "` gave `Ok(42)`;
- `"abc"` gave `Err(ParseIntError { kind: InvalidDigit })`;
- the empty text gave an `Err` that we turned into a message with `map_err`.

Notice that the **error is part of the function's type**. A caller sees from the signature that this can fail, and must decide what to do.

### 6.3 The ? operator

Passing errors up through several functions would need a `match` at every step. The `?` operator does it in one character. In `parse_and_double`:

```rust
let n: i32 = s.trim().parse()?;
```

`parse()` returns a `Result`. The `?` means: **if it is `Ok(v)`, give me `v` and carry on; if it is `Err(e)`, return that error from this function immediately**. It is an early `return` written as an operator. It works the same on `Option` (a `None` returns `None` early). It is similar to an exception propagating up, with one difference: you can **see** each place where it can happen, because every `?` is written in the code.

You can model the idea in Python. The helper below stops at the first failing step, like a chain of `?`:

```python run
def parse_all(texts):
    """Return ("ok", [numbers]) or ("err", first bad text), like a chain of ?."""
    numbers = []
    for text in texts:
        try:
            numbers.append(int(text))
        except ValueError:
            return ("err", text)           # the early return that ? would do
    return ("ok", numbers)

print(parse_all(["1", "2", "3"]))
print(parse_all(["1", "x", "3", "y"]))
print(parse_all([]))
```
```text
('ok', [1, 2, 3])
('err', 'x')
('ok', [])
```

The second call never looks at `"3"` or `"y"`: the first error ends it. The empty list is a success with nothing in it.

> **Predict the output.** In `parse_and_double`, what does `parse_and_double("7")` return? And what does `first_even(&[2]).unwrap_or(-1)` return?

<details><summary>Answer</summary>

`Ok(14)` and `2`. The text `"7"` parses to 7 and is doubled, and wrapped in `Ok`. `first_even(&[2])` is `Some(2)`, so `unwrap_or(-1)` gives `2`; the default `-1` is used only for `None`.

</details>

### 6.4 A tiny Option in Python

Python has no `Option`, but you can feel the idea with a small class. Here is only the start (the problems ask you for the rest):

```python run
class Some:
    def __init__(self, value):
        self.value = value

    def unwrap_or(self, default):
        return self.value

class Nothing:
    def unwrap_or(self, default):
        return default

def first_even(numbers):
    for n in numbers:
        if n % 2 == 0:
            return Some(n)
    return Nothing()

print(first_even([1, 3, 4, 6]).unwrap_or(-1))
print(first_even([1, 3]).unwrap_or(-1))
```
```text
4
-1
```

The caller always receives an object that has `unwrap_or`, so there is no `None` to forget about. This is the Rust idea expressed in Python.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a function box 'parse_and_double' with three stacked steps: 'trim', 'parse()?', 'n * 2'. From the box draw two exit arrows: a green one labelled 'Ok(42)' at the bottom, and a red one labelled 'Err(ParseIntError)' leaving from the second step with the label '? returns early here'. Beside it draw Python's version: a red lightning bolt labelled 'ValueError flies out' crossing several call frames, with the note 'not visible in the signature'."

## 7. Cargo.toml, crates and semantic versions

### 7.1 A project with a dependency

A Rust package is a **crate**; crates.io is the package index. `cargo add` does for Rust what `uv add` does for Python: it edits `Cargo.toml`, and the next build downloads and locks it. We add a tiny random-number crate:

```bash
cargo new dice
cd dice
cargo add fastrand
```

```text
    Creating binary (application) `dice` package
    Updating crates.io index
      Adding fastrand v2.5.0 to dependencies
             Features:
             + alloc
             + std
             - getrandom
             - js
    Updating crates.io index
     Locking 1 package to highest Rust 1.100.1 compatible version
```

(Machine-specific: the version, which is "the newest at the time of writing".) `Cargo.toml` after the command:

```text
[package]
name = "dice"
version = "0.1.0"
edition = "2024"

[dependencies]
fastrand = "2.5.0"
```

Write `src/main.rs` to use it:

```rust
fn main() {
    fastrand::seed(14);
    let roll = fastrand::u8(1..=6);
    println!("rolled {roll}");
}
```

```bash
cargo run
```

```text
 Downloading crates ...
  Downloaded fastrand v2.5.0
   Compiling fastrand v2.5.0
   Compiling dice v0.1.0 (/home/you/lab/dice)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.34s
     Running `target/debug/dice`
rolled 1
```

(Machine-specific: the path, the timing and the rolled number, because the seed gives the same number only for the same crate version.) Cargo downloaded the crate, compiled it and **then** your program, and ran it.

### 7.2 Cargo.toml and Cargo.lock

The two files have exactly the roles of `pyproject.toml` and `uv.lock` (core.25):

| File | Written by | Says | In git? |
|---|---|---|---|
| `Cargo.toml` | you (and `cargo add`) | what the project **accepts**: version ranges | yes |
| `Cargo.lock` | cargo only | what was **chosen**: exact versions and checksums | yes for programs; libraries may leave it out |
| `target/` | cargo | the build products | no |

The lock file for our project, in full:

```text
# This file is automatically @generated by Cargo.
# It is not intended for manual editing.
version = 4

[[package]]
name = "dice"
version = "0.1.0"
dependencies = [
 "fastrand",
]

[[package]]
name = "fastrand"
version = "2.5.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "da7c62ceae207dd37ea5b845da6a0696c799f85e97da1ab5b7910be3c1c80223"
```

Every crate has an **exact version** and a **checksum** (a fingerprint of the downloaded file: if the file differs, the build refuses it). `cargo tree` shows the dependency tree:

```bash
cargo tree
```

```text
dice v0.1.0 (/home/you/lab/dice)
└── fastrand v2.5.0
```

Two more forms appear in real `Cargo.toml` files. Adding a crate **with features**, and a crate used **only for tests**:

```bash
cargo add serde --features derive
cargo add --dev pretty_assertions
```

```text
[dependencies]
fastrand = "2.5.0"
serde = { version = "1.0.229", features = ["derive"] }

[dev-dependencies]
pretty_assertions = "1.4.1"
```

(Only the resulting file is shown; the command output was a list of the crates added.) A dependency is either a **plain text** (`"2.5.0"`) or a **table** (`{ version = ..., features = [...] }`). And `[dev-dependencies]` is the Rust name of the `dev` group of core.25: needed to test, not to run. When you read a `Cargo.toml` from Python with `tomllib`, you see both forms:

```python run
import tomllib

cargo_toml = """
[package]
name = "dice"
version = "0.1.0"
edition = "2024"

[dependencies]
fastrand = "2.5.0"
serde = { version = "1.0.229", features = ["derive"] }

[dev-dependencies]
pretty_assertions = "1.4.1"
"""
data = tomllib.loads(cargo_toml)
for section in ("dependencies", "dev-dependencies"):
    for name, spec in data.get(section, {}).items():
        print(f"{section:17s} {name:18s} {type(spec).__name__:5s} {spec}")
```
```text
dependencies      fastrand           str   2.5.0
dependencies      serde              dict  {'version': '1.0.229', 'features': ['derive']}
dev-dependencies  pretty_assertions  str   1.4.1
```

A reader that expects every value to be a string will crash on `serde`, and one that only looks at `[dependencies]` will miss `pretty_assertions`. Both are traps that the problems of this module ask you to fix.

### 7.3 Semantic versions and what a requirement means

Crates use **semantic versioning**: a version is `MAJOR.MINOR.PATCH`. A change of MAJOR may break your code; MINOR adds features compatibly; PATCH fixes bugs. In `Cargo.toml` a version like `"2.5.0"` is **not** "exactly 2.5.0". It is a **requirement**, and by default it means *caret*: "2.5.0 or any newer compatible version".

| Requirement | Same as | Allows | Does not allow |
|---|---|---|---|
| `"1.2.3"` or `"^1.2.3"` | `>=1.2.3, <2.0.0` | `1.2.3`, `1.9.0` | `1.2.2`, `2.0.0` |
| `"^0.2.3"` | `>=0.2.3, <0.3.0` | `0.2.9` | `0.3.0` |
| `"^0.0.3"` | `>=0.0.3, <0.0.4` | `0.0.3` | `0.0.4` |
| `"~1.2.3"` | `>=1.2.3, <1.3.0` | `1.2.9` | `1.3.0` |
| `"~1.2"` | `>=1.2.0, <1.3.0` | `1.2.7` | `1.3.0` |
| `">=1.0, <2"` | exactly that | `1.5.0` | `2.0.0` |
| `"=1.2.3"` | exactly one version | `1.2.3` | everything else |
| `"*"` | any version | all | |

(These are the rules of the Cargo book, the official documentation; see Further reading.) Two points to remember.

1. **Caret treats the left-most non-zero number as the "breaking" one.** In `1.x.y`, a new minor is compatible. In `0.2.y`, the **minor** is the breaking part, so `^0.2.3` stops at `0.3.0`. In `0.0.y`, even the patch is breaking.
2. A **comma** means AND: `">=1.0, <2"` needs both parts.
3. Comparison operators on a **partial** version (`">1.2"`, `"<=1.2"`) follow slightly different rules in real Cargo (the missing parts act as wildcards, so `">1.2"` means "above the whole 1.2.x series"). The Cargo book has the details; the problems of this module avoid that case.

Our own PyO3 project (section 8) shows the caret at work. Its `Cargo.toml` asks for `pyo3 = "0.28.2"`, and the lock file recorded `0.28.3`: the **newest compatible** version at that time (`>=0.28.2, <0.29.0`). The lock keeps it fixed from then on, until you ask for an update with `cargo update`.

You can feel the caret rule with ordinary tuples in Python, because version numbers compare as tuples:

```python run
def in_caret_range(version, low, high):
    """low <= version < high, versions written as (major, minor, patch)."""
    return low <= version < high

print(in_caret_range((1, 9, 0), (1, 2, 3), (2, 0, 0)))    # ^1.2.3 allows 1.9.0
print(in_caret_range((2, 0, 0), (1, 2, 3), (2, 0, 0)))    # ^1.2.3 refuses 2.0.0
print(in_caret_range((0, 2, 9), (0, 2, 3), (0, 3, 0)))    # ^0.2.3 allows 0.2.9
print(in_caret_range((0, 3, 0), (0, 2, 3), (0, 3, 0)))    # ^0.2.3 refuses 0.3.0
```
```text
True
False
True
False
```

> **Predict the output.** Does `"~1.2"` allow `1.3.0`? Does `"^1.2"` allow `1.9.9`? Does `"^0.0.3"` allow `0.0.4`?

<details><summary>Answer</summary>

`"~1.2"` does **not** allow `1.3.0` (tilde fixes the minor: `>=1.2.0, <1.3.0`). `"^1.2"` **does** allow `1.9.9` (`>=1.2.0, <2.0.0`). `"^0.0.3"` does **not** allow `0.0.4`: with two leading zeros, even the patch number is the breaking one.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a horizontal number line of versions 0.2.3, 0.2.9, 0.3.0, 1.2.3, 1.9.0, 2.0.0. Above it draw three coloured brackets: '^1.2.3' from 1.2.3 up to (not including) 2.0.0; '~1.2.3' from 1.2.3 up to (not including) 1.3.0; '^0.2.3' from 0.2.3 up to (not including) 0.3.0. Mark the excluded right ends with open circles and the included left ends with filled circles. Below, draw an arrow from the line to a box 'Cargo.lock: pins one exact version inside the bracket'."

## 8. Rust inside Python: PyO3 and maturin with uv

### 8.1 The pieces

Python can load **compiled extension modules**: shared libraries (a `.so` file on Linux, `.pyd` on Windows) that Python imports like a normal module. For years these were written in C. Today you can write them in Rust with two tools:

- **PyO3** is a Rust crate (a library) that lets Rust code define Python functions and modules, and converts values between Python and Rust.
- **maturin** is a build tool that compiles the Rust crate into a Python wheel and installs it.

uv knows maturin as a **build backend** (the thing named in `[build-system]` of `pyproject.toml`, core.13). You do not call maturin yourself:

```bash
uv init --lib --build-backend maturin speedy
```

```text
Initialized project `speedy` at `/home/you/lab/speedy`
```

It created these files (output of `find`, sorted):

```text
./.gitignore
./.python-version
./Cargo.toml
./README.md
./pyproject.toml
./src/lib.rs
./src/speedy/__init__.py
./src/speedy/_core.pyi
./src/speedy/py.typed
```

A **Python project and a Rust crate in one folder**. `pyproject.toml` (the `authors` line that uv adds from your git settings is left out here: it would contain your name and e-mail):

```text
[project]
name = "speedy"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.11"
dependencies = []

[tool.maturin]
module-name = "speedy._core"
python-packages = ["speedy"]
python-source = "src"

[tool.uv]
cache-keys = [{ file = "pyproject.toml" }, { file = "src/**/*.rs" }, { file = "Cargo.toml" }, { file = "Cargo.lock" }]

[build-system]
requires = ["maturin>=1.0,<2.0"]
build-backend = "maturin"
```

The `[build-system]` table says "to build this project, use maturin". `[tool.maturin]` says the compiled module is called `speedy._core`. The `cache-keys` tell uv to **rebuild when a `.rs` file changes**. And `Cargo.toml`:

```text
[package]
name = "speedy"
version = "0.1.0"
edition = "2024"

[lib]
name = "_core"
# "cdylib" is necessary to produce a shared library for Python to import from.
crate-type = ["cdylib"]

[dependencies]
# "extension-module" tells pyo3 we want to build an extension module (skips linking against libpython.so)
# "abi3-py39" tells pyo3 (and maturin) to build using the stable ABI with minimum Python version 3.9
pyo3 = { version = "0.28.2", features = ["extension-module", "abi3-py39"] }
```

`crate-type = ["cdylib"]` means "make a shared library for another language to load". The `abi3` feature builds against Python's **stable ABI**, so one compiled file works for several Python versions. (Machine-specific: the PyO3 version; PyO3 changes its API between versions, so read the template that *your* uv generated.)

### 8.2 The Rust side

We replace `src/lib.rs` with three functions:

```rust
use pyo3::exceptions::PyOverflowError;
use pyo3::prelude::*;

#[pymodule]
mod _core {
    use super::*;

    /// Add two numbers, failing instead of wrapping around.
    #[pyfunction]
    fn add(a: i64, b: i64) -> PyResult<i64> {
        a.checked_add(b)
            .ok_or_else(|| PyOverflowError::new_err("i64 overflow"))
    }

    /// Sum a list of integers.
    #[pyfunction]
    fn sum_list(values: Vec<i64>) -> i64 {
        values.iter().sum()
    }

    /// Count primes below `limit` by trial division.
    #[pyfunction]
    fn count_primes(limit: u64) -> u64 {
        let mut count = 0;
        for n in 2..limit {
            let mut is_prime = true;
            let mut d = 2;
            while d * d <= n {
                if n % d == 0 {
                    is_prime = false;
                    break;
                }
                d += 1;
            }
            if is_prime {
                count += 1;
            }
        }
        count
    }
}
```

What is new here, in Python words:

- `#[pymodule] mod _core { ... }` declares a Python module called `_core`.
- `#[pyfunction]` marks a Rust function as callable from Python.
- The parameter types are the **contract**: `a: i64` means "Python must give an `int` that fits in 64 bits". PyO3 converts it for you, and raises a `TypeError` or `OverflowError` itself if it cannot.
- A function that can fail returns `PyResult<T>`, which is a `Result` whose error is a Python exception. `add` uses `checked_add` from section 3: instead of wrapping, it turns the overflow `None` into a Python `OverflowError`.

The Python side is two small files. `src/speedy/__init__.py` re-exports the functions, and `_core.pyi` tells editors and type checkers (core.16) what they look like:

```python
from speedy._core import add, count_primes, sum_list

__all__ = ["add", "count_primes", "sum_list"]
```

```text
def add(a: int, b: int) -> int: ...
def count_primes(limit: int) -> int: ...
def sum_list(values: list[int]) -> int: ...
```

### 8.3 Build and call it

```bash
uv sync
```

```text
Using CPython 3.11.18
Creating virtual environment at: .venv
Resolved 1 package in 1ms
   Building speedy @ file:///home/you/lab/speedy
      Built speedy @ file:///home/you/lab/speedy
Prepared 1 package in 19.40s
Installed 1 package in 0.99ms
 + speedy==0.1.0 (from file:///home/you/lab/speedy)
```

(Machine-specific: the path and the time. The 19 seconds is the **first** build: it downloaded PyO3 and its helper crates from crates.io and compiled them. Later builds compile only your changes. The Rust build products take space: `target/` was about 190 MB here, which is why it is in `.gitignore`.) `uv sync` saw the maturin backend, ran cargo, and installed the result into `.venv` as an **editable** install. The project now has a `Cargo.lock` too (15 crates for this one) and a `uv.lock`. Call the module:

```bash
uv run python -c "import speedy; print(speedy.add(2, 3)); print(speedy.count_primes(100))"
```

```text
5
25
```

There are 25 primes below 100, which matches what you know. Now the error paths:

```python
import speedy
speedy.add(2**63 - 1, 1)     # in range for Python, overflows the Rust i64 sum
speedy.add(2**70, 1)         # too big to become an i64 at all
speedy.add("a", 1)           # not an int
```

```text
OverflowError: i64 overflow
OverflowError: Python int too large to convert to C long
TypeError: argument 'a': 'str' object cannot be interpreted as an integer
```

(Each line is the message of the exception caught in a `try`.) The first error is **ours**: the `checked_add` found no room in an `i64`. The second and third come from **PyO3's conversion** of the arguments, before our function even ran. The type signature in Rust became real argument checking in Python.

### 8.4 From Python hints to a Rust signature

The mapping is mostly mechanical, and the problems of this module use it:

| Python hint | Rust parameter type | Note |
|---|---|---|
| `int` | `i64` | fixed width: bigger Python ints raise `OverflowError` |
| `float` | `f64` | |
| `bool` | `bool` | |
| `str` | `&str` (parameter) / `String` (result) | a borrowed text in, an owned one out |
| `list[int]` | `Vec<i64>` | the list is **copied** into a Rust vector |
| `Optional[X]` | `Option<X>` | `None` becomes `None` |

A function that can fail returns `PyResult<T>`. For simplicity, the problem of this module wraps **every** return value in `PyResult<...>`.

### 8.5 Measure, do not guess

Now the point of the exercise: does it help? Python code, pure Python function against the Rust one, same task (count the primes below 200,000 by trial division):

```python
def count_primes_py(limit):
    count = 0
    for n in range(2, limit):
        is_prime = True
        d = 2
        while d * d <= n:
            if n % d == 0:
                is_prime = False
                break
            d += 1
        if is_prime:
            count += 1
    return count
```

Both returned `17984` on the test machine (a check that the Rust version is right comes **first**, always). The times, best of three runs, **measured on the machine that built this chapter** (yours will differ):

| Task | Pure Python | Rust, debug profile | Rust, release profile |
|---|---|---|---|
| `count_primes(200_000)` | about 235 to 245 ms | about 22 ms | about 12 ms |
| sum of a list of 1,000,000 ints | `sum(data)`: about 4.6 to 4.9 ms | not measured | `sum_list(data)`: about 10 to 11 ms |

Two lessons, and the second one surprises people.

1. **Where the work is a Python loop, Rust wins big**: about twenty times here, with a release build, and about eleven times with a debug build. (The default build uv ran on the test machine used the release profile: the folder `target/release` appeared. Setting `profile = "dev"` under `[tool.maturin]` gave the slower debug build. **Always say which you measured.**)
2. **Where Python already runs in C, Rust can lose.** `sum(data)` is a built-in written in C that walks the list directly. `sum_list` must first **convert** the whole Python list into a Rust `Vec<i64>` (a million objects copied) before it can add anything. The crossing of the boundary cost more than the work saved: Rust was about **twice as slow**.

Remember this table every time someone says "rewrite it in Rust".

> **Predict the output.** You call `speedy.count_primes(10)` a million times in a loop, each call counting the primes below 10. Is the Rust version much faster than the Python version? Why, or why not?

<details><summary>Answer</summary>

Probably **not much**, and possibly slower. Each call does almost no work (a handful of numbers), so the time is dominated by the **call itself**: converting the argument, entering Rust, converting the result back to a Python `int`. Rust helps when one call does **a lot** of work, so the fixed cost of crossing is small compared with the saving. Batch the work: one call for a big input beats a million calls for tiny ones. We did not measure this exact case here, so test it yourself (it is part of the lab).

</details>

### 8.6 The GIL

core.24 explained the **GIL**, the lock that lets only one thread run Python bytecode at a time. Rust code called through PyO3 runs while holding it by default, so a long Rust function blocks other Python threads. PyO3 offers a way to release the GIL during pure-Rust work (see its guide for the API of your version), and Python also has optional **free-threaded** builds. Neither changes the main lesson: first decide whether the work belongs in Rust at all (section 10).

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a Python program on the left and a Rust function box on the right with a bridge between them labelled 'PyO3 boundary'. Case 1, 'one big call': a single arrow crossing the bridge carrying a heavy box 'count_primes(200000)', and inside Rust a long bar 'the loop, 12 ms'. Case 2, 'a million tiny calls': a thousand small arrows crossing the bridge, each with a toll booth 'convert argument, convert result', and almost no bar inside Rust. Case 3, 'sum_list(data)': a list of one million boxes being copied one by one into a Rust Vec before the sum, with the note 'the copy cost more than the sum saved'."

## 9. How real projects do it

You do not have to take this on faith: the **packages installed in this course's environment** carry the evidence. A wheel records which tool built it, and a compiled Rust extension is a single `.so` file inside the package. This block looks at the installed packages (those that are not installed on your machine are skipped):

```python run
import importlib.metadata as metadata

def build_info(distribution_name):
    try:
        dist = metadata.distribution(distribution_name)
    except metadata.PackageNotFoundError:
        return None
    generator = ""
    for file in dist.files or []:
        if file.name == "WHEEL":
            for line in file.locate().read_text(encoding="utf-8").splitlines():
                if line.startswith("Generator:"):
                    generator = line.split(":", 1)[1].strip().split(" ")[0]
    compiled = sorted(f.name for f in dist.files or [] if str(f).endswith((".so", ".pyd")))
    return dist.version, generator, compiled

for name in ["polars-runtime-32", "pydantic-core", "tokenizers", "safetensors"]:
    info = build_info(name)
    if info is None:
        print(f"{name:18s} not installed here")
    else:
        version, generator, compiled = info
        print(f"{name:18s} {version:8s} built by {generator:9s} compiled file: {', '.join(compiled)}")
```
```text
polars-runtime-32  2.1.0    built by maturin   compiled file: _polars_runtime.abi3.so
pydantic-core      2.50.4   built by maturin   compiled file: _pydantic_core.cpython-314-x86_64-linux-gnu.so
tokenizers         0.23.3   built by maturin   compiled file: tokenizers.abi3.so
safetensors        0.8.0    built by maturin   compiled file: _safetensors_rust.abi3.so
```

(Machine-specific: versions and the exact file names, which include your Python version and platform.) On the machine that built this chapter, each of these installed packages was **built by maturin** and contains a compiled extension file. The `polars` package you import is a thin Python layer; the engine is in a separate wheel (`polars-runtime-32` here) that holds the compiled Rust. This is the pattern of section 8, at the scale of a real project: **a Python API on the outside, a Rust engine on the inside, one build tool between them**.

Programs written in Rust and installed through Python tools, such as uv and Ruff, follow the same idea: you install a wheel with `pip` or `uv`, and what lands on your `PATH` is a compiled Rust program. We only claim what can be seen in the public repositories and in installed packages: these projects contain Rust code and are distributed to Python users as wheels. Why their authors chose Rust is for them to say.

What the projects have in common is **where** the Rust sits: in a **hot loop** that runs for a long time on a lot of data (table operations, validation of thousands of objects, tokenising text, reading tensors), behind an API that stays in Python. They did not rewrite the *application* in Rust; they rewrote the *engine*.

## 10. When a rewrite is worth it

### 10.1 Amdahl's law

Suppose a function takes 90% of your program's time, and you make it **ten times** faster. How much faster is the **whole program**? Not ten times. The other 10% did not change:

> new time = (1 - f) + f / s
> overall speedup = 1 / ((1 - f) + f / s)
>
> where **f** is the fraction of time spent in the part you speed up, and **s** is the speedup of that part.

```python run
def overall_speedup(fraction, speedup):
    return 1 / ((1 - fraction) + fraction / speedup)

print("fraction of time  speedup of that part  whole program")
for fraction in (0.10, 0.50, 0.90, 0.99):
    for speedup in (10, 1000):
        print(f"{fraction:14.0%} {speedup:16d}x {overall_speedup(fraction, speedup):15.2f}x")
print("limit when the part becomes free, f = 0.9:", round(1 / (1 - 0.9), 2))
```
```text
fraction of time  speedup of that part  whole program
           10%               10x            1.10x
           10%             1000x            1.11x
           50%               10x            1.82x
           50%             1000x            2.00x
           90%               10x            5.26x
           90%             1000x            9.91x
           99%               10x            9.17x
           99%             1000x           90.99x
limit when the part becomes free, f = 0.9: 10.0
```

Read it. A part that is **10% of the time** can never give you more than a 1.11x speedup, even if it becomes infinitely fast. Even a part that is 90% of the time caps the whole program at **10x**. The slowest part you did not touch decides the result. This is the reason for the first rule of speeding up programs: **measure first**.

### 10.2 A checklist before you write any Rust

1. **Profile.** Is there a hot spot at all? Use `cProfile` (core.20). If no function holds a large share of the time, there is nothing to rewrite.
2. **Use Python better first.** A better algorithm, a built-in (`sum`, `sorted`), NumPy or Polars vectorised code (da.02, da.14) often gives the whole speedup with no new language.
3. **Estimate with Amdahl.** Take the fraction `f` from the profile and a **realistic** `s` (section 8.5 measured about 20 for a pure loop and about 0.5 for a list copy). Is the overall speedup worth the work?
4. **Count the boundary.** One call with big data, or many tiny calls? Does the data need copying?
5. **Count the cost.** A second language, a compiler in your build, wheels per platform, a team that must read Rust. A 2x speedup of a function that runs once a day is almost never worth it.
6. **Measure again, with a release build, and say what you measured.**

> **Try it.** A report takes 100 seconds. The profile shows that 60 of them are spent in one parsing function. A Rust version of that function is 30 times faster. How long does the report take afterwards? Is it worth it if the report runs once a week?

<details><summary>Answer</summary>

The parsing part falls from 60 s to 2 s; the other 40 s stay. The new time is 42 s, a speedup of about **2.4x** (not 30x). Whether that is worth it depends on the **cost of the rewrite** against the **58 seconds saved** each time it runs: once a week, almost certainly not; ten thousand times a day, perhaps. Checking first whether a Python-side fix (a better parser, `polars.read_csv`, a vectorised step) gets most of that for free is the cheaper move.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a bar of length 100 split into a 60-unit red segment 'parse' and a 40-unit blue segment 'everything else'. Below it, draw the same bar after a 30x speedup of the red part: the red segment shrinks to 2 units, the blue stays at 40, total 42. Label the arrow 'overall 2.4x, not 30x'. Add a second, thin example where the red segment is only 10 units and the whole program improves by just 1.1x."

## 11. Common traps

### 11.1 Fighting the borrow checker with clone everywhere

`.clone()` on every error message makes the program compile, and quietly copies big data. A clone is the right answer sometimes, but first ask: can this function **borrow** instead of own (`&T`)? Read the note in E0382: it says exactly that.

### 11.2 unwrap() as a habit

`unwrap()` is fine in a quick experiment and in a test. In a real program, each `unwrap()` is a possible panic. Prefer `match`, `unwrap_or`, or return the `Result` with `?`.

### 11.3 Mixing integer types

Rust never converts between number types silently. `u32 * f64` is an error; write `x as f64`. And `usize` (lengths, indexes) is a different type from `i32`. Plan the types at the start.

### 11.4 Measuring a debug build

A debug build can be many times slower than a release build (section 8.5). Compare Python only with a **release** build, and write down which one you used.

### 11.5 The boundary

Tiny calls in a loop, converting big lists on every call, passing strings back and forth: these can make Rust slower than Python (section 8.5). Batch the work: one call, big input.

### 11.6 Rewriting before profiling

The most expensive mistake in this chapter. See section 10.

### 11.7 Expecting `0.x` versions to behave like `1.x`

`"0.2.3"` allows `0.2.9` but **not** `0.3.0`. In a `0.x` crate, the minor number is the breaking one. Pin tighter or read the changelog when you update such a crate.

### 11.8 Forgetting that the compiler is a teacher

Beginners skim error messages. Read the whole thing: the headline, the **labels on your code** (they tell the story in order), and the help. Most errors in this chapter were fixed by exactly what the help suggested, and for the rest `rustc --explain E0382` gives a page with examples.

### 11.9 What to read next

This chapter stopped at the edge of the language on purpose. The next topics, in the order most books teach them: **generics and traits**, **lifetimes** (the reason `&` references sometimes need names like `'a`), **closures and iterators**, **collections**, **threads and `async`**. The official book, "The Rust Programming Language", covers them all and is free online (see Further reading).

## 12. Project: a mini borrow checker

**Goal.** Build the heart of the Rust compiler's ownership check as a Python program over a **tiny language**. Each line is one statement about names, and the checker reports every mistake with its **line number**. You have already met all the ideas: moves (section 4.1), clones, borrows and the readers-and-a-writer rule (4.4).

### 12.1 The language

One statement per line. Blank lines and lines that start with `#` are ignored (but they still count for line numbers). Names are single words. **Values** are things that own data (`let a`); **references** are borrows of a value (`borrow r a`).

| Statement | Meaning in Rust | What it does |
|---|---|---|
| `let a` | `let a = String::from(..);` | a new value `a`, owned |
| `move a b` | `let b = a;` | `b` takes the value, `a` is moved |
| `clone a b` | `let b = a.clone();` | `b` gets a copy, `a` is unchanged |
| `borrow r a` | `let r = &a;` | `r` is a shared reference to `a` |
| `borrow_mut r a` | `let r = &mut a;` | `r` is a mutable reference to `a` |
| `use x` | `println!("{x}");` | reads `x` (a value or a reference) |
| `end r` | `r` is not used any more | the borrow `r` stops being alive |

The mistakes it can report, as `(line, code)` pairs:

| Code | When |
|---|---|
| `unknown-name` | a name is used before it was created |
| `redefined` | a statement creates a name that already exists |
| `wrong-kind` | a value statement (`move`, `clone`, `borrow`, `borrow_mut`) gets a reference name, or `end` gets a value name |
| `use-after-move` | a moved value is moved, cloned, borrowed or used |
| `move-while-borrowed` | `move a b` while a borrow of `a` is alive |
| `use-while-mut-borrowed` | `use a` or `clone a b` while a **mutable** borrow of `a` is alive |
| `borrow-conflict` | `borrow` while a mutable borrow of `a` is alive, or `borrow_mut` while **any** borrow of `a` is alive |
| `use-after-end` | `use r` or `end r` on a reference that already ended |
| `bad-statement` | an unknown word or the wrong number of arguments |

Rules for the checker: a statement with an error has **no effect** (the state stays as it was) and checking goes on with the next line. Each statement reports **at most one** error: the first check that fails, in the order of the table above (for instance `move a b` checks `unknown-name`, then `wrong-kind`, then `use-after-move`, then `move-while-borrowed`, then `redefined`).

### 12.2 A first version: moves and shared borrows

We implement `let`, `move`, `clone`, `borrow`, `use` and `end`, with **shared** borrows and the move rules. The harder rules (`borrow_mut` and the three codes about conflicts) are your extension, and the last problem of this module (p015) asks for the complete checker.

```python run
def check_program(text):
    errors = []
    kind = {}                 # name -> "value" or "ref"
    state = {}                # value name -> "owned" or "moved"; ref name -> "live" or "ended"

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        op, *args = line.split()

        def fail(code):
            errors.append((number, code))

        def need_value(name):
            """Checks shared by move, clone and borrow. Returns an error code or None."""
            if name not in kind:
                return "unknown-name"
            if kind[name] != "value":
                return "wrong-kind"
            if state[name] == "moved":
                return "use-after-move"
            return None

        if op == "let" and len(args) == 1:
            (a,) = args
            if a in kind:
                fail("redefined")
            else:
                kind[a], state[a] = "value", "owned"
        elif op in ("move", "clone", "borrow") and len(args) == 2:
            if op == "borrow":
                new, src = args
            else:
                src, new = args
            problem = need_value(src) or ("redefined" if new in kind else None)
            if problem:
                fail(problem)
            elif op == "move":
                state[src] = "moved"
                kind[new], state[new] = "value", "owned"
            elif op == "clone":
                kind[new], state[new] = "value", "owned"
            else:
                kind[new], state[new] = "ref", "live"
        elif op == "use" and len(args) == 1:
            (x,) = args
            if x not in kind:
                fail("unknown-name")
            elif kind[x] == "value" and state[x] == "moved":
                fail("use-after-move")
            elif kind[x] == "ref" and state[x] == "ended":
                fail("use-after-end")
        elif op == "end" and len(args) == 1:
            (r,) = args
            if r not in kind:
                fail("unknown-name")
            elif kind[r] != "ref":
                fail("wrong-kind")
            elif state[r] == "ended":
                fail("use-after-end")
            else:
                state[r] = "ended"
        else:
            fail("bad-statement")
    return errors

good = """
let a
borrow r a
use r
end r
move a b
use b
"""
bad = """
let a
move a b
use a
clone a c
let b
borrow r b
end r
use r
frobnicate a
use nobody
"""
print("good program:", check_program(good))
print("bad program :", check_program(bad))
```
```text
good program: []
bad program : [(4, 'use-after-move'), (5, 'use-after-move'), (6, 'redefined'), (9, 'use-after-end'), (10, 'bad-statement'), (11, 'unknown-name')]
```

Check the second answer by hand against the table, line by line (the blank first line is line 1, so `let a` is line 2):

| Line | Statement | Result |
|---|---|---|
| 2 | `let a` | fine |
| 3 | `move a b` | fine: `b` owns the value, `a` is moved |
| 4 | `use a` | **use-after-move** |
| 5 | `clone a c` | **use-after-move** (cloning a moved value) |
| 6 | `let b` | **redefined**: `b` already exists |
| 7 | `borrow r b` | fine: `b` is owned |
| 8 | `end r` | fine |
| 9 | `use r` | **use-after-end** |
| 10 | `frobnicate a` | **bad-statement** |
| 11 | `use nobody` | **unknown-name** |

Our checker gave exactly these six errors. The good program is clean: the borrow `r` ended **before** `a` was moved, which is the rule of section 4.4.

### 12.3 Extend it

Real Rust would also reject the following program. Our first version accepts it, because it does not know about mutable borrows or about moving a value that is still borrowed:

```text
let a
borrow r a
move a b
use r
```

The reference `r` is alive when `a` is moved, so `r` would point at a value that no longer lives in `a`. Rust reports this as "cannot move out of `a` because it is borrowed". Here the code is `move-while-borrowed` on line 3.

> **Try it.** Add the missing rules to the checker: track the live borrows of each value, add `borrow_mut`, and report `move-while-borrowed`, `borrow-conflict` and `use-while-mut-borrowed` as the table says. Run it on the program above, and on these two:
>
> ```text
> let a
> borrow_mut w a
> borrow r a
> use w
> ```
>
> ```text
> let a
> borrow r1 a
> borrow r2 a
> borrow_mut w a
> end r1
> end r2
> borrow_mut w2 a
> ```
>
> What does each report?

<details><summary>Answer</summary>

Your checker should report these three results. For the program of this section (`let a`, `borrow r a`, `move a b`, `use r`): `[(3, 'move-while-borrowed')]`. For the first Try-it program: `[(3, 'borrow-conflict')]`, because the mutable borrow `w` is alive when the shared borrow is requested (the `use w` on line 4 is fine). For the second: `[(4, 'borrow-conflict')]`, because two shared borrows are alive when line 4 asks for a mutable one. A statement with an error has **no effect**, so `w` never exists, and line 7 (`borrow_mut w2 a`), which comes after both shared borrows ended, is accepted.

</details>

Problem **p015** of this module is the full version of this project, with tests for each rule and for their interaction.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a program of six numbered lines on the left (let a / borrow r a / use r / end r / move a b / use b). On the right, draw a table of two columns: names, and their state, updated line by line: after line 2 'r: live shared borrow of a'; after line 4 'r: ended'; after line 5 'a: moved, b: owned'. Show a second program where line 5 comes before line 4, and a red marker 'move-while-borrowed' on line 5."

## Summary

- **Rust** is compiled and statically typed, with no garbage collector. The compiler checks types and **ownership** before the program runs, so a class of bugs (use after free, data races, forgotten `None`) becomes a compile error.
- Install with **rustup**; `cargo new`, `cargo run`, `cargo check`, `cargo build --release`. A **debug** build is for development; compare speed only with **release**.
- Variables are immutable unless `let mut`. Shadowing makes a new variable. Number types have a **fixed width**: `checked_add` gives `Option`, `wrapping_add` wraps, a plain `+` panics in a debug build.
- A function signature declares every type: `fn name(a: i32) -> i32`. The last expression without a semicolon is the return value.
- **Ownership:** one owner per value; assignment and passing to a function **move** it; `clone()` copies; simple types (`Copy`) copy by themselves. **Borrowing:** `&T` shared (many), `&mut T` exclusive (one); never both at once. A borrow lasts until its **last use**.
- Structs and `impl` for data and methods; enums carry data; `match` must cover **every** variant.
- No null: `Option<T>` (`Some` / `None`). No exceptions: `Result<T, E>` (`Ok` / `Err`). `?` returns the error early. `unwrap()` panics: avoid it in real code.
- `Cargo.toml` holds version **requirements** (caret by default: `"1.2.3"` is `>=1.2.3, <2.0.0`; for `0.x` the minor is the breaking part; `~` fixes the minor); `Cargo.lock` holds the **exact** versions and checksums. `[dev-dependencies]` is for tests.
- **PyO3** exposes Rust functions to Python; **maturin** builds the wheel; uv uses maturin as a build backend (`uv init --lib --build-backend maturin`). Rust types in the signature become Python argument checking. Many popular packages are built this way.
- **Measure.** Rust was about twenty times faster than a pure-Python loop and about twice **slower** than the built-in `sum` once a list had to be copied across the boundary.
- **Amdahl:** overall speedup = 1 / ((1 - f) + f / s). Profile first, use better Python first, batch the calls, and say which build you measured.
- A borrow checker is bookkeeping: for each value, know whether it is owned or moved, and how many shared and mutable borrows are alive.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can say, in one sentence each, how Rust differs from Python in typing, memory and errors.
- [ ] I can install Rust, create a project with `cargo new`, and run it.
- [ ] I can read a function signature such as `fn push_one(v: &mut Vec<i32>)` and say what it asks for.
- [ ] I can explain what `let`, `let mut` and shadowing do.
- [ ] I can say what happens at `250u8 + 10` with `checked_add`, `wrapping_add` and a plain `+` in a debug build.
- [ ] I can explain a **move**, a **clone** and a **borrow**, and why `let b = a;` makes `a` unusable for a `String`.
- [ ] I can state the borrow rule (many shared or one mutable) and read E0382 and E0502.
- [ ] I can write a `match` that covers every variant of an enum.
- [ ] I can explain `Option`, `Result` and `?`, and why `unwrap()` is risky.
- [ ] I can read `Cargo.toml` and `Cargo.lock` and say what `^1.2.3`, `~1.2` and `^0.2.3` allow.
- [ ] I can describe how PyO3 and maturin put a Rust function into a Python package, and run it with uv.
- [ ] I can compute a whole-program speedup with Amdahl's law, and say when a rewrite is not worth it.

## Further reading

- *The Rust Programming Language* (the "Rust Book", rust-lang.org/learn): free online. Chapters 3 (types, functions), 4 (ownership), 5 and 6 (structs, enums, match), 9 (errors) and 10 to 13 (generics, traits, lifetimes, closures, iterators) are the natural next steps.
- *Rust by Example* (doc.rust-lang.org/rust-by-example): short programs, good for typing along.
- The Cargo Book (doc.rust-lang.org/cargo): the exact rules for version requirements (the table in section 7.3), features and workspaces.
- `rustc --explain E0382` (and any other error code): a full page per error.
- The PyO3 user guide (pyo3.rs) and the maturin user guide: the API changes between versions, so read the version that matches your `Cargo.toml`.
- core.24 (CPython internals) and core.20 (profiling and performance) in this course; da.14 for Polars and Parquet, an example of a Python API on top of a Rust engine.
