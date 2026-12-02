## Hint 1

When is the prediction made, and which tickets exist at that moment? Which tickets does the whole-log count add to the ones that
exist?

## Hint 2

Look at the second row of the table: the honest feature, when served honestly, gives the same AUC as when evaluated offline. What
does that tell you about where the 0.882 came from? For the "catch it" part, think about two decisions: how you cut the data into
train and test, and how you compute a feature for a row.

## Hint 3

```text
leak = future tickets (customers cancel -> call support) are almost the label
no failure: right types, right ranges, no exception -> a data error, invisible to code tests
catch: time-based split; features "as of" t0 (event_time < t0); suspicious: one feature explains almost everything
per-feature test: "does it use only data that existed before the moment of prediction?"
```
