# Word and character n-grams

Chapter sections 2.3 and 2.4. An **n-gram** is `n` consecutive tokens (word n-grams) or `n` consecutive characters (character n-grams). With `analyzer="char_wb"` scikit-learn builds the character n-grams **inside each word, padded with one space on both sides**, so the word `cat` is
read as `" cat "`. Feature names come out **sorted alphabetically** (a space sorts before letters). Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
from sklearn.feature_extraction.text import CountVectorizer

doc = "not good at all"
bigrams = CountVectorizer(ngram_range=(2, 2)).fit([doc]).get_feature_names_out().tolist()
chars = CountVectorizer(analyzer="char_wb", ngram_range=(3, 3)).fit(["cat"]).get_feature_names_out().tolist()
both = CountVectorizer(ngram_range=(1, 2)).fit([doc]).get_feature_names_out().tolist()
print("word bigrams:", bigrams)
print("char 3-grams of cat:", chars)
print("unigrams and bigrams together:", len(both))
```

## Example

For the word `go` with `analyzer="char_wb", ngram_range=(2, 2)` the padded text is `" go "`, whose 2-grams are `' g'`, `'go'`, `'o '`; sorted: `[' g', 'go', 'o ']`.

## After you answer

Why does the vocabulary grow so fast when you add n-grams (the chapter's reviews: 38 words, 1,121 with bigrams), and why does `not good` help a sentiment model?
