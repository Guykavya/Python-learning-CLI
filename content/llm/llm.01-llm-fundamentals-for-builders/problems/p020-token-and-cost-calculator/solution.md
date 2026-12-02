## Approach

Every piece is small and testable; the value is in the **composition** and in the honesty rules: the tool says when its prices are placeholders, refuses nonsense input with a message that names the model and the field, and exits non-zero when nothing meets the limits so that it can guard a design decision in CI. The contract in the problem is the chapter's `llmcost` module; your tests mirror the chapter's with new numbers.

## Code

See `reference.py` of this problem (about 150 lines).

## Cost

All calculations are `O(models)`; reading two small files.

## Another way

Extensions from the chapter: a `--breakdown` option for the cost of input versus output; a prompt-caching planner (how much of the system prompt is stable?); a small sensitivity table that varies one assumption at a time; and a check that warns when the estimated input uses more than 80% of a model's context window.
