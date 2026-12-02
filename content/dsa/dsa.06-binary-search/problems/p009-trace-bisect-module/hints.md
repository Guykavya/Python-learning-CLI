## Hint 1

Which two of the functions find the first and the last place for a value among equal ones? Where does `insort` put a new value that equals an existing one?

## Hint 2

`bisect_left(a, v)` is the number of elements smaller than `v`. `bisect_right(a, v)` is the number of elements smaller than or equal to `v`. Work these out by counting, one line at a time. `insort` changes the list, so later lines see the new list.

## Hint 3

```
a = [10, 20, 20, 20, 30, 40]
lines 1-3: for each value, count "< v" and "<= v" in the current a
insort(a, 25) -> print a ; insort(a, 5) -> print a   (list changes)
bisect_left(a, 20, 2, 4): count only inside the slice a[2:4], answer is an index of the whole list
key=len: compare len(word) with the number, the number itself is not changed
empty list: how many elements are smaller than 7?
```
