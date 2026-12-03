## Approach

Follow the table of names line by line. The only methods that change a name's state are `let` (sets owned),
`move` (source moved, destination owned), `clone` (destination owned) and `drop` (dropped). A method that
raises changes nothing, because `_need_owned` is called first.

```text
state after each step (o = owned, m = moved, d = dropped)
let x, let y        x:o y:o
move x z            x:m y:o z:o      show -> valid: ['y', 'z']  gone: ['x']
clone z w           x:m y:o z:o w:o
drop z              x:m y:o z:d w:o  show -> valid: ['w', 'y']  gone: ['x', 'z']
clone z q           z is dropped -> error, q never created
move y x            x:o y:m z:d w:o  show -> valid: ['w', 'x']  gone: ['y', 'z']
drop y              y is moved -> error
                                     show -> valid: ['w', 'x']  gone: ['y', 'z']
```

## Code

Nothing to write for a trace. Run the script afterwards to check yourself.

## Complexity

Not applicable. Each method does one dictionary lookup, and `show` sorts the names.

## Another way

Write the script's meaning as Rust: `let x = String::from(..); let y = ..; let z = x; let w = z.clone();`
then `z` goes out of scope. The `move("y", "x")` line is `let x = y;`, a **new** variable that happens to be
called `x` again, which Rust allows (shadowing).
