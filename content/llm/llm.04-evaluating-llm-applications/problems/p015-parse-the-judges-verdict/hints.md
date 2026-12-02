## Hint 1

Two layers: structured first (JSON), then plain words. In the word layer, what makes a reply ambiguous? Why must you compare whole words and not use `in` on the string?

## Hint 2

```text
JSON: obj = json.loads(text[first "{": last "}" + 1]); if it is a dict with a str "verdict": map lower-case to True/False/None
words = set(re.findall(r"[a-z]+", text.lower()));  pos = words & {"pass","correct"};  neg = words & {"fail","incorrect"}
only pos -> True; only neg -> False; else None
```
