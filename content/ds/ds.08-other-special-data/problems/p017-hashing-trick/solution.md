## Walk-through

Buckets: cat 0, act 0, dog 2, log 2, bug 6, help 1. Two collisions: bucket 0 (`cat`, `act`) and bucket 2 (`dog`, `log`). Four of the 8 buckets are used.

## The lesson

A sum of character codes ignores the **order** of the letters, so every anagram collides: a poor hash. `dog` and `log` collide by accident (`314` and `322` differ by exactly 8). Real hashes (murmur3 in `HashingVectorizer`) mix the letters thoroughly and use
thousands of buckets: collisions become rare but not impossible, and in the chapter's experiment 64 columns cost eight points of accuracy (0.861), 256 about one (0.920), and 2^16 columns matched the vocabulary model (0.933). The price of having no vocabulary: you cannot map a column back to a word, so word-level explanations are lost.
