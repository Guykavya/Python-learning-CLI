## Hint 1

For each word, try the suffixes in order and stop at the first match whose remainder is long enough. `running` ends with `ing`: `7 − 3 = 4 >= 3`, so the stem is `runn`.

## Hint 2

`studies` ends with `es` (not `ing`, not `ed`): `7 − 2 = 5`, so `studi`. `is` ends with `s`, but `2 − 1 = 1 < 3`, so it is returned unchanged. `happily` ends with `ly`: `happi`. `bus`: `3 − 1 = 2 < 3`, unchanged.
