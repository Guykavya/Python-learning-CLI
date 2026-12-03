## Hint 1

Run the tests and read the first failure: which input was it, what did you expect and what did you get? Each of the
three bugs has its own test. Look at the **regular expression** and ask what it accepts between `${{` and `}}`. Look
at `lookup` and ask two things: what happens when a name is missing, and how many names does it follow? Compare with
the statement: "one name at a time, to any depth".

## Hint 2

```
bug 1  value = context.get(first, {})   and   value.get(rest, "")   -> a missing name silently becomes "" / {}: raise KeyError
bug 2  the pattern  \$\{\{ (\S+) \}\}   -> exactly one space on each side. Use \s* on both sides instead.
bug 3  path.partition(".")  -> only splits once, then looks up "event.pull_request.number" as ONE key. Split on every dot and
       walk: for part in path.split("."): if not a dict or part not in value: raise KeyError(path); value = value[part]
```
