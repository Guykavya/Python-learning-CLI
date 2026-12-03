**1. Memory.** Python frees memory while the program runs: every object has a reference count, and when it falls to
zero the object is freed; a cycle collector finds loops that counting alone would miss. That is flexible and
convenient, but it costs time on every assignment and the work happens at run time. Rust has no collector. Every value
has **exactly one owner**, and when the owner goes out of scope the value is dropped. The compiler checks the rule
(moves, borrows) **before** the program runs, so there is no counting and no pause, and a whole family of bugs (use
after free, two writers) cannot compile. The price is paid by the programmer, who must satisfy the compiler.

**2. The bridge.** With PyO3 and maturin, Rust is compiled into a shared library (a `.so` file) that Python imports
like any module. At the border each argument and result is **converted**: a Python `int` becomes an `i64` (and raises
`OverflowError` if it does not fit), and a Python `list` is **copied** into a Rust `Vec`. So every call has a fixed
cost, and a big copy has a cost proportional to the data. The chapter measured it: for a pure Python loop
(`count_primes`) Rust was about twenty times faster in a release build, but `sum_list` was about twice as **slow** as the
built-in `sum`, which already runs in C and needs no copy.

**3. Threads.** The GIL lets one thread run Python bytecode at a time. A Rust function called through PyO3 runs
**holding** the GIL by default, so a long call blocks other Python threads unless you release it on purpose (or use a
free-threaded build). The bridge therefore does not give parallelism by itself.

**4. The decision.** Do not rewrite before you measure. First **profile**: find the hot spot. Then try Python-side fixes
(a better algorithm, a built-in, NumPy or Polars). Then **estimate with Amdahl's law**: if the function takes only 10% of
the time, even an infinite speedup gives at most 1.11x overall; if it takes 60 s of 100 s and Rust is 30x faster, the
program becomes 42 s, about 2.4x, not 30x. Count the boundary (one big call or a million small ones?) and the cost (a
second language, a compiler, wheels for each platform). Finally measure again with a **release** build and say what you
measured. The rewrite is worth it for a long-running loop that dominates the time, on a lot of data, behind an API
that stays in Python; it is not worth it for a function that runs once a day or is already a C built-in.

**Checklist: your answer should mention**
- [ ] ★ Python frees memory at run time (reference counting plus a cycle collector); Rust uses ownership (one owner, freed when it goes out of scope), checked by the compiler, with no collector
- [ ] ★ Crossing the bridge converts or copies data (int to `i64`, list into a `Vec`), so every call has a cost and `sum_list` was slower than the built-in `sum`
- [ ] The GIL: Rust called through PyO3 holds it by default, so the bridge does not by itself give parallel threads
- [ ] Amdahl's law: the overall speedup depends on the fraction of time (a 10% part gives at most 1.11x; 60 s of 100 s at 30x gives about 2.4x)
- [ ] Profile first and try Python-side fixes (algorithm, built-ins, NumPy or Polars) before writing any Rust
- [ ] Rust wins for a long loop on a lot of data (one big call), and the build must be a release build when you measure

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
