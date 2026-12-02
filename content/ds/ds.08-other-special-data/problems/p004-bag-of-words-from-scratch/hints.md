## Hint 1

Three jobs: tokenise each document, build the sorted vocabulary and an index `word -> column`, then count. A sparse matrix is built from three parallel lists: rows, columns and values of the non-zero entries.

## Hint 2

```text
tokens = [findall(pattern, d.lower()) for d in docs]
vocab = sorted(set of all tokens);  index = {word: j}
for each document i: count its tokens;  for each distinct token: rows.append(i), cols.append(index[token]), vals.append(count)
X = csr_matrix((vals, (rows, cols)), shape=(n_docs, len(vocab)))
```
