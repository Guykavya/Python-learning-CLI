**The commands**

```bash
cargo new rustlab
cd rustlab
ls -a
# put the program of the Source section into src/main.rs
cargo run
cargo check
cargo run
# put the broken main in, then
cargo run
```

**Step 3.** Cargo prints a `Compiling rustlab ...` line, a `Finished` line for the `dev` profile, and a `Running`
line with the path of the program, then your program's own line. On the author's test run, the program printed:

```text
hello has 5 letters
```

**Step 4.** The second `cargo run` does not print `Compiling`: nothing changed, so cargo reuses the program in
`target/debug/` and only runs it. (`cargo check` only checks the code and builds no program.)

**Step 5, the error.** The first line of the error is

```text
error[E0382]: borrow of moved value: `a`
```

It is about two lines of the program. `let b = a;` **moves** the `String` from `a` into `b`: a `String` is not
`Copy`, so the compiler labels the declaration of `a` with "move occurs because `a` has type `String`, which does
not implement the `Copy` trait" and the line `let b = a;` with "value moved here". The next line, `length(&a)`, tries
to **borrow** `a` after that move and is labelled "value borrowed here after move". The value has one owner, and that
owner is now `b`, so `a` may not be used. The compiler also suggests cloning. (The exact drawing of arrows and the
paths depend on your compiler version; read yours.)

**Step 6, two fixes.**
(a) `let b = a.clone();` makes a second, independent `String`. Both names are valid, and the program prints
`hello has 5 letters`. It costs a copy of the text.
(b) Delete `let b = a;` and print `{a}`: one owner, one borrow, no copy. This is usually the better fix, because it
does not copy data that nobody needs twice.

**Step 7.** `.gitignore` lists `/target`: the folder holds build products (the compiled program and many
intermediate files). It is large and rebuildable, like `.venv`, so it is not committed.

**Self-check list.** You are done when all of these are true:

- [ ] `cargo new` made `Cargo.toml`, `src/main.rs`, `.gitignore` and a `.git` folder
- [ ] `cargo run` printed a line with `hello`, the number `5` and the word `letters`
- [ ] The second `cargo run` skipped the `Compiling` line
- [ ] The broken program did **not** run: the compiler printed `error[E0382]` and no program was produced
- [ ] You can point at the line where the value moved and the line where it was used again
- [ ] Both fixes compile and run, and you can say why (b) copies nothing
- [ ] You know `target/` is rebuildable and not committed

**Checklist: your answer should mention**
- [ ] ★ The error is E0382, "borrow of moved value": `let b = a;` moved the `String`, so using `a` afterwards is rejected at compile time
- [ ] ★ A `String` is moved, not copied, because it does not implement `Copy`; a value has exactly one owner
- [ ] Two fixes: `.clone()` (a second independent value) or do not move at all (keep one owner and borrow with `&`)
- [ ] `length(&a)` borrows the string, so the original program keeps ownership in `main`
- [ ] `target/` holds build products and is in `.gitignore`

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
