## Approach

Answer each question with a **claim** and a **reason**, and name the files precisely. Question 1 is about the
difference between a range (what you accept) and an exact list (what you use). Question 2 is about moving a
manual, forgettable step into the command itself.

## Code

No code. The model answer is in `answer.md`.

## Complexity

Not applicable.

## Another way

Use an analogy: `pyproject.toml` is a shopping list ("milk, any brand"), `uv.lock` is the receipt (this exact
brand and bottle), `.venv` is the fridge. You share the list and the receipt; nobody ships the fridge. For `uv run`:
`activate` is "remember to put on your seat belt"; `uv run` is a car that does not start until the belt is on.
