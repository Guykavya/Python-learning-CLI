## Hint 1

Walk the characters from the first `{` with three variables: the depth, "am I inside a string?", and "was the previous character a backslash inside a string?". Which characters change which variable?

## Hint 2

```text
in a string: if escaped: escaped = False (this character was escaped);  elif ch == "\\": escaped = True;  elif ch == '"': leave the string
outside: '"' enters a string; '{' depth += 1; '}' depth -= 1, and at depth 0: json.loads(text[start:i+1])
end of text without depth 0: raise ParseError("... not closed ...")
```
