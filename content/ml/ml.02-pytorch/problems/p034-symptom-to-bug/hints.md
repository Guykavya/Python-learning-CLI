## Hint 1

For each story, ask what the number or pattern means. What is ln 10? What does a loss that is fine until it suddenly is `nan` say about
the size of the steps? What does a batch look like when the data are sorted by label and nothing shuffles them?

## Hint 2

The six bugs, in order, are among the chapter's ten (section 10.1 table): learning rate far too high, parameters not being updated,
overfitting (not a code bug), sorted data with no shuffle, `.detach()` in forward, softmax before cross-entropy. The checks come from
section 10.2 and the `diagnose` helper of section 10.3.
