## Approach

Answer each of the four questions with a claim and a reason, and tie the last one to a measurement. The common
thread: Rust is faster **where the work is a loop in Python**, because the compiler does the memory bookkeeping
before the program runs, and it is useless where the work is already in C, where the call itself dominates, or where
the hot spot is a small part of the total time.

## Code

No code. The model answer is in `answer.md`.

## Complexity

Not applicable.

## Another way

Use a restaurant picture. Python is a kitchen with a manager who keeps counting who still needs each plate
(reference counting) and one cook allowed at the stove at a time (the GIL). Rust is a kitchen where every plate has
exactly one name on it and is cleared the moment that person leaves (ownership). The bridge is the pass-through
window between two kitchens: it is worth building only if a lot of food goes through for each trip.
