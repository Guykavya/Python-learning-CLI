# Parse the judge's verdict

Chapter section 5.1. A judge (a model, or here a simulated grader) replies with text. Your code must turn it into a verdict **without guessing**: an unreadable reply is a failure of the judge, to be counted, not a "probably pass".

Write `parse_verdict(text)` returning `True` (pass), `False` (fail) or `None` (cannot tell):

1. If the text contains a JSON object (from the first `{` to the last `}`) that parses to a dict with a string `"verdict"`: read it, lower-case; `"correct"` or `"pass"` → `True`; `"incorrect"` or `"fail"` → `False`; any other value → `None`. (A broken JSON object falls back to step 2.)
2. Otherwise look at the **words** of the lower-cased text (`re.findall(r"[a-z]+", ...)`): a **positive** word is `pass` or `correct`, a **negative** word is `fail` or `incorrect`. Only positive words → `True`; only negative words → `False`; both kinds, or neither → `None`.

(Whole words only: `incorrect` is not the word `correct`.)

## Example

```text
"PASS"                                   ->  True          "Verdict: fail"           ->  False
'{"verdict": "incorrect", "reason": "x"}' ->  False         "I think it might pass or fail"  ->  None
```
