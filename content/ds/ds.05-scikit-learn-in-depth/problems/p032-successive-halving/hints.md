## Hint 1

For `(12, 3, 100, 900)`: how many times can you multiply 100 by 3 without passing 900? How many times can you multiply 1 by 3 without passing 12? Take the smaller count.

## Hint 2

The candidates go `12, ceil(12/3) = 4, ceil(4/3) = 2`; the samples go `100, 300, 900`. For the second call possible = 3 (50, 100, 200) is smaller than required = 5.
