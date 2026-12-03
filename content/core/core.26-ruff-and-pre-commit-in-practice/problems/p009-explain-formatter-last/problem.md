# Explain: formatter last

A teammate sets up a hook that runs `ruff format`, and **then** `ruff check --fix`. Their commits sometimes fail
in CI at `ruff format --check`, although the hook "formatted everything". Another teammate says "just add
`--unsafe-fixes` so that all findings are fixed in one go".

Write in `answer.md` (6 to 10 sentences, in your own words):

1. Why should the formatter run **after** the lint fixes? Say what can go wrong with the order above.
2. What is a **safe** fix and what is an **unsafe** fix? Use two examples from the chapter (one safe, and an unsafe
   one such as `== None` to `is None`, or a mutable default argument), and say what could change.
3. What should the team do before they turn `--unsafe-fixes` on?

Use the chapter (sections 5.2 and 5.4) to check yourself. Then compare with the model answer and rate yourself.
