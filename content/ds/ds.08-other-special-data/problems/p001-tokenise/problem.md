# Tokenise

Chapter section 2.1. A **token** is the unit a text model counts, usually a word. scikit-learn's default rule is a regular expression: lower-case the text, then take every run of **two or more** letters, digits or underscores.

Write `tokenize(text)` returning the list of tokens, using the pattern `(?u)\b\w\w+\b` on the lower-cased text (`re.findall`). The `(?u)` makes `\w` understand non-English letters too.

Look at what the rule does: punctuation disappears; one-letter words are dropped; `can't` becomes `can` (the `'t` is a one-letter token) and `isn't` becomes `isn`; digits are kept.

## Example

```text
tokenize("I can't log in!! My Password isn't working, order #4412 failed.")
  -> ['can', 'log', 'in', 'my', 'password', 'isn', 'working', 'order', '4412', 'failed']
tokenize("a b c") -> []
```
