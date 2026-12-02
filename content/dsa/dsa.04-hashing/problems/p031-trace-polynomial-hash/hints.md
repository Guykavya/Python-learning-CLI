## Hint 1

`abc` is worked in the instructions. Do the same steps for `cab`: which number does each letter get, and what is `h` after each letter? (new `h` = old `h` * 31 + letter, then % 101.)

## Hint 2

Compare `abd` with `abc`: which steps are identical, so you can reuse their values? For `zz`, the second step starts from the first step's result: do not restart from 0.

## Hint 3

Compute `ga` step by step. Compare its final hash with the one for `abc`: what do you notice, and what is the name for two different words with the same hash?
