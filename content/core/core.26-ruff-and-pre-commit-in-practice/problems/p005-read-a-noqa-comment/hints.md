## Hint 1

Split the job in two. First: where does the comment start? Walk the characters while remembering whether you are
inside a quote, and stop at the first `#` outside one. Second: given only the comment text, how do you check that it
starts with `noqa` and how do you read what follows? A regular expression with an optional group for `: codes`
helps. What does an unset optional group give you in `match.group(...)`?

## Hint 2

```
find the index of the first '#' outside quotes (track `quote`, skip the char after a backslash); none -> return None
comment = line[index:]
m = re.match(r"^#\s*noqa(?:\s*:\s*(?P<codes>.*))?$", comment, re.IGNORECASE)
no match -> None ; m.group("codes") is None -> "all"
for word in re.split(r"[,\s]+", codes.strip()):
    if word does not match [A-Z]+[0-9]+ fully: break
    add word to the set
return the set, or None when it is empty
```
