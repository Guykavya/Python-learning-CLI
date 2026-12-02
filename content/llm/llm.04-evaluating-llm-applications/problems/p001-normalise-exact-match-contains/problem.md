# Normalise, exact match, contains

Chapter section 4.1. The cheapest answer checks compare **normalised** text, so that `"30 Days."` and `"30 days"` are the same. Write the chapter's three functions:

- `words(text)`: `re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())`: lower case, runs of letters, and numbers (with an optional minus sign and decimals) as single tokens; everything else (spaces, punctuation, commas, `$`) separates words;
- `normalise(text)`: the words joined with single spaces;
- `exact_match(pred, gold)`: the normalised texts are equal;
- `contains_phrase(pred, phrase)`: the normalised `phrase` appears **inside** the normalised `pred` as a substring.

Note what this rule does **not** do: `1,000` is two tokens (`1` and `000`), so it is **not** equal to `1000`; articles are not removed.

## Example

```text
normalise("Within 30 days, please!")   ->  "within 30 days please"
contains_phrase("It weighs 2.9 kg.", "2.9 kg")  ->  True
```
