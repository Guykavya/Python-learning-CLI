## Hint 1

Dense memory is rows × columns × bytes per number. For CSR, count the number of stored values, and give each its 8-byte value and its 4-byte column index; the row pointers are one per row.

## Hint 2

Which operations need every entry of the matrix, including the zeros? Centring subtracts a (non-zero) mean from every cell.
