## Model answer

1. **`TRIE`**: many prefix queries on a fixed word list; each costs the prefix length, not 50,000 scans. (A sorted list with `bisect` is just as good here.)
2. **`BUILTIN`**: one plain search; `"ERROR 503" in text` runs in C and is linear in practice.
3. **`KMP`**: a stream; KMP's whole state is one integer, so nothing needs to be stored or re-read.
4. **`KMP`**: the smallest period `p = n - pi[n - 1]` must be `< n` and divide `n` (or the trick `s in (s + s)[1:-1]`).
5. **`RK`**: many patterns of the **same length**: one pass, compare each window's hash with a set of 500 hashes, verify hits.
6. **`MANACHER`**: all palindromes in `O(n)`; expanding around centres is `O(n**2)` on repetitive DNA.
7. **`Z`**: "how much of the reference's beginning matches at each position" is the definition of the Z-function of `reference + text` (capped at its length).
8. **`RK`**: binary search on the length, and test each length with prefix hashes in `O(n)`: `O(n log n)`.

**Why not the tempting alternative (two examples).**

- **Task 5 with `BUILTIN`:** 500 calls of `find` in a loop each scan the whole book, so the book is read 500 times. Rabin-Karp reads it once and checks each window against all 500 words with one set lookup. KMP would also need 500 passes, one per pattern.
- **Task 7 with `KMP`:** the prefix function's state after reading `text[i]` is the longest prefix of the reference that **ends** at `i`. The task asks for the longest prefix that **starts** at `i`, which is what `z[m + i]` gives directly. Rebuilding that from KMP states is possible but roundabout.
- (Also good) **Task 2 with `KMP`:** correct, but slower in Python than the C built-in and more code; nothing about the task needs KMP's special powers.

**Checklist: your answer should mention**
- [ ] ★ labels: 1 `TRIE`, 2 `BUILTIN`, 3 `KMP`, 4 `KMP`, 5 `RK`, 6 `MANACHER`, 7 `Z`, 8 `RK`
- [ ] tasks 1 and 2: many prefix queries (or sorted list + bisect); one plain search, no algorithm
- [ ] tasks 3, 4: a **stream** with a one-integer state; period `n - pi[n - 1]` **divides** `n`
- [ ] task 5: many patterns of **equal length**, one pass, verify hash hits
- [ ] task 6: `O(n)` for all centres; task 7: matches **starting at** each position
- [ ] task 8: hashing **plus binary search** on the length
- [ ] ★ two tempting tools explained (e.g. `BUILTIN` for task 5 reads the book 500 times)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
