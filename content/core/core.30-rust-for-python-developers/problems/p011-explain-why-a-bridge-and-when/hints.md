## Hint 1

For each question, find one concrete picture. Memory: who decides when a value is freed, a runtime that counts
users while the program runs, or a compiler that decides before it runs? Bridge: what has to happen to a Python
`list` before a Rust function can sum it? Decision: what did the chapter measure for `sum_list`, and what does
Amdahl's law say about a function that is only 10% of the time?

## Hint 2

```
memory:   Python = reference counting + cycle collector (work at run time, flexible)
          Rust   = ownership: one owner, freed when the owner goes out of scope (decided at compile time, no collector)
bridge:   PyO3 compiles Rust to a shared library that Python imports; arguments and results are CONVERTED
          (an int becomes i64, a list is copied into a Vec) -> every call has a fixed cost
GIL:      one thread runs Python bytecode at a time; Rust called through PyO3 holds it unless you release it
decision: sum_list was slower than built-in sum (copy cost); Amdahl: 10% of the time -> at most 1.11x
          steps: profile -> use Python better (algorithm, built-ins, NumPy/Polars) -> estimate with Amdahl
                 -> count the boundary -> count the cost -> measure a release build
```
