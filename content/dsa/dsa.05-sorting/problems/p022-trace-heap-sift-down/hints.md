## Hint 1

Start at the last index that has a child. Write its index, its value, and the index and value of its child. Is the child bigger than the parent? If you swap, does the swapped item have children of its own?

## Hint 2

For the next start index, compare the parent with **both** children. Is any child bigger than the parent? If not, the loop stops at once: which lines does the trace print in that case?

## Hint 3

For the root, which child is the larger one? After the swap, the moved value sits one level lower: compare it with its two children again. How long does it keep sinking, and where does it stop?
