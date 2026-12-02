## Hint 1

The program has two phases. What does the first loop find, and what does the second one search inside?

## Hint 2

Phase 1: start with `bound = 1`; while `f(bound) < 500`, print a line and double the bound. Note that the line is printed before doubling and the loop test uses the current `bound`. Phase 2 searches the first `i` with `f(i) >= 500` in `[bound // 2, bound)`: if `ok` then `hi = mid`, else `lo = mid + 1`.

## Hint 3

```
bound = 1
while f(bound) < 500: print "double: f(", bound, ") =", f(bound) ; bound *= 2
print "bound", bound
lo, hi = bound // 2, bound
while lo < hi:
    mid = (lo + hi) // 2
    ok = f(mid) >= 500
    print "lo hi mid f(mid) ok" ; update
print "answer", lo
```
Remember that `print` puts a space between every argument, also inside `f( 1 )`.
