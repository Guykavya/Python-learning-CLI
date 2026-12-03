# Lab: your first Rust program

**Goal.** Create a Rust project with cargo, run a small program that **borrows** a `String`, and then cause the
use-after-move error on purpose and read what the compiler says.

This is a **lab**: it needs the real Rust toolchain, so no automatic test can check it. You check yourself against
the list in the model answer. Install Rust first if you have not (chapter section 2.1: `rustup`; check with
`rustc --version` and `cargo --version`). Work in a **new folder outside this course**, for example `~/rustlab`.

**Source.** The program for `src/main.rs`:

```rust
fn length(s: &String) -> usize {
    s.len()
}

fn main() {
    let a = String::from("hello");
    let n = length(&a);
    println!("{a} has {n} letters");
}
```

Notice `length(&a)`: the function **borrows** the string (`&String`), so `main` keeps ownership.

The broken version for step 5 changes only `main`:

```rust
fn main() {
    let a = String::from("hello");
    let b = a;
    let n = length(&a);
    println!("{b} has {n} letters");
}
```

**Task.**

1. `cargo new rustlab` and `cd rustlab`. List the files (`ls -a`): find `Cargo.toml`, `src/main.rs` and `.gitignore`.
2. Replace `src/main.rs` with the program above.
3. Run `cargo run`. Read the three lines cargo prints before your program's output (compiling, finished, running).
4. Run `cargo check`, and then `cargo run` again. What is different about the second `cargo run`?
5. Replace `main` with the broken version and run `cargo run`. Read the error from the top: which error code, which
   line, which variable, and what are the labels "move occurs because ..." and "value moved here" pointing at?
6. Fix it **twice**: (a) by cloning (`let b = a.clone();`), (b) by deleting the `let b = a;` line and printing `a`
   (change `{b}` to `{a}`). Run each version.
7. Find the line `target` in `.gitignore`, and say why it is there.

**What to write in `answer.md`.** (1) The output line your program printed in step 3, (2) the **first line** of the
compiler error from step 5 (the line that starts with `error[`), (3) in your own words, what the error means and
which two lines of the program it is about, (4) the one-line change you chose for each fix and which one you
prefer, (5) what `target/` is.
