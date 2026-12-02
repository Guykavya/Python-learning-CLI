# Lenient JSON parsing

Chapter section 4.2. You ask for "one JSON object and nothing else", and still get replies like *"Sure! Here is the JSON:"* followed by a Markdown code fence. A strict `json.loads` rejects them; a lenient parser finds the object and reports clearly when it cannot.

Write the exception class `ParseError(ValueError)` and `parse_json_lenient(text)` returning a `dict`:

1. Remove every Markdown code fence marker: three backticks optionally followed by `json` (use `re.sub`).
2. Find the first `{`. None → `ParseError("no JSON object found in the reply")`.
3. Scan forward to the **matching** `}`: count `{` and `}` depth, but **ignore braces inside JSON strings** (track whether you are inside a `"…"` string, and that `\"` is an escaped quote, not the end of the string).
4. When the depth returns to 0, `json.loads` that slice and return it; if it is not valid JSON (for example a trailing comma) raise `ParseError` whose message starts with `"invalid JSON"`.
5. If the text ends before the object closes, raise `ParseError` with a message containing `"not closed"` (the reply looks cut off).

Only the **first** complete object is returned.

## Example

```text
'Sure! Here is the JSON:\n```json\n{"total": 10}\n```\nAnything else?'   ->  {"total": 10}
'{"note": "use } carefully", "n": 1}'                                        ->  {"note": "use } carefully", "n": 1}
'{"total": 10'                                                               ->  ParseError("... not closed ...")
```
