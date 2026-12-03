## Hint 1

Keep a small table with one row per name and the words `owned`, `moved` or `dropped`. After every call, change
only the rows that call really changes. Which names does `move("x", "z")` change? What does `move("y", "x")`
do to a name `x` that is already in the table as `moved`?

## Hint 2

```
let x, let y        : x owned, y owned
move x z            : x moved, z owned           -> show 1
clone z w           : w owned (z unchanged)
drop z              : z dropped                  -> show 2
clone z q           : z is not owned -> prints "error: ..." ; q is NOT created
move y x            : y moved ; x becomes owned AGAIN (a new owner may reuse a name)   -> show 3
drop y              : y is moved -> prints "error: ..." ; nothing changes                -> show 4
```
