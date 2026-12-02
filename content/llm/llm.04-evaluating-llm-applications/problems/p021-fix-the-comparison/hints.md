## Hint 1

Each test names one symptom. "The averages moved although the shared cases are identical": which ids do the sums run over? "Everything counts as better": which comparison operator counts a tie? "p = 0.02 for a result that is not that convincing": what does a two-sided test do to the tail probability?

## Hint 2

Compute `ids` first and use only `ids` everywhere; `improved` uses `>`; `ties` is the rest; `p = min(1, 2 * tail(changed, min(improved, worsened)))`.
