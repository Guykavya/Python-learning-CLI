# Hashing trick

Chapter section 7.1. A `CountVectorizer` keeps a dictionary of every word. The **hashing trick** assigns each token to a column with a hash function (`column = hash(token) mod n_features`): no vocabulary to learn or store, but different words can **collide** in the same column.
Here the hash is a toy one: the **sum of the character codes** (`ord`) of the word, modulo 8 buckets. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Useful character codes: `a`=97, `b`=98, `c`=99, `d`=100, `e`=101, `f`=102, `g`=103, `h`=104, `l`=108, `o`=111, `p`=112, `t`=116, `u`=117.

```python
words = ["cat", "act", "dog", "log", "bug", "help"]

def toy_hash(w):
    return sum(ord(c) for c in w) % 8

buckets = {w: toy_hash(w) for w in words}
for w in words:
    print(f"{w}: {sum(ord(c) for c in w)} -> bucket {buckets[w]}")
groups = {}
for w, b in buckets.items():
    groups.setdefault(b, []).append(w)
for b in sorted(groups):
    if len(groups[b]) > 1:
        print("collision in bucket", b, ":", groups[b])
print("buckets used:", len(groups), "of 8")
```

## Example

`"ab"` has character codes `97 + 98 = 195`, and `195 % 8 = 3`, so it would print `ab: 195 -> bucket 3`.

## After you answer

`cat` and `act` collide for a reason that has nothing to do with chance. Which property of this hash is responsible, and why would a real hash function (with a large number of buckets) make accidental collisions rare, but never impossible?
