# Validate an answer's citations

Chapter section 7.2. A model's answer comes back as JSON: `{"answerable": bool, "answer": str, "citations": [source numbers], "quotes": [exact words from a cited source]}`. Before showing it, **check it against the sources**. Write the chapter's `validate_answer(data, sources, min_support=0.6)` returning a list of problem strings (empty = acceptable). `tokenize` and the helpers `_norm(text)` (lowercase, whitespace collapsed) and `_numbers(text)` (the set of number strings) are given in `starter.py`.

In this order:

1. `answerable` must be a `bool`, else return `["'answerable' must be true or false"]`. If it is `False` (an honest refusal), return `[]`.
2. `citations` must be a non-empty list of `int`s, else return `["an answer needs a non-empty list of integer citations"]`.
3. Every citation must be the `n` of a source, else return `[f"citation {unknown} does not match any source (valid: {sorted numbers})"]` (`unknown` = the list of bad numbers).
4. With `cited_text` = the texts of the cited sources joined with a space, collect **all** of these problems:
   - each quote whose `_norm` is not inside `_norm(cited_text)`: `f"the quote {quote[:50]!r} does not appear in the cited sources"`;
   - numbers in the answer that are not in the cited text: `f"the answer contains numbers not found in the cited sources: {sorted(missing)}"`;
   - if the answer has tokens and less than `min_support` of its **distinct** tokens appear in the cited text's tokens: `f"only {support:.0%} of the answer's words appear in the cited sources (need {min_support:.0%})"`.

The tests check the key words of each problem.
