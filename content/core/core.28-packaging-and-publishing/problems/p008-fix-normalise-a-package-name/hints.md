## Hint 1

Run the tests and read the first failure: which input was it, and what did you get? Compare the statement with the
function line by line. The statement names three properties: lower case, "any of three separators", and "a run
becomes one hyphen". Which of the three does the one line of code not have at all? What does a regular expression
need to match **several** characters in a row instead of one?

## Hint 2

```
re.sub(PATTERN, "-", name).lower()
PATTERN = a character class holding   -   _   .   (the dot needs no escape inside [])   followed by +
```
