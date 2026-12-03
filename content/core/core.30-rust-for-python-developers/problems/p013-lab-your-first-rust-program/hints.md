## Hint 1

Read the error message from the top and slowly. The first line gives the error code and a short title. Then the
arrow gives a file and a line. Under it, two or three source lines are shown, each with a short label. Which line
creates `a`? Which line gives the value away? Which line tries to use it again?

## Hint 2

```
cargo new rustlab ; cd rustlab        (creates Cargo.toml, src/main.rs, .gitignore, a git repository)
cargo run                             (Compiling ... Finished ... Running ... then your output)
broken main: "let b = a;" moves the String into b; "length(&a)" then borrows a moved value -> E0382
fix (a): let b = a.clone();           two independent strings
fix (b): remove "let b = a;" and print {a}      one owner, nothing moved
```

If `cargo` is not found, open a new terminal after installing, or run `source "$HOME/.cargo/env"`.
