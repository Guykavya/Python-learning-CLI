## Approach

Let cargo do the project layout, the build and the run, and only read what it prints. The error is the lesson:
the compiler tells you the line where the value moved and the line where you tried to use it, and it suggests a fix.

## Code

See the commands and the two fixes in `answer.md`.

## Complexity

Not applicable.

## Another way

You can skip cargo and compile one file directly with `rustc main.rs` and run `./main`. Cargo is what real projects
use, because it also fetches crates and keeps `Cargo.lock`. A third fix for the broken program is to pass the string
by reference to the function and never move it: the original program already does that.
