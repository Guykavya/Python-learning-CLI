## Hint 1

`fake_stream` yields pieces with index `0, 1, 2, …` and raises when the index reaches `fail_after`. With `fail_after = 3` the pieces with index 0, 1 and 2 get through.

## Hint 2

`print(e)` prints the exception's message. With `fail_after = 0` the very first step raises, so `shown` is still empty. With `fail_after = 9` (more than five pieces) the stream completes.
