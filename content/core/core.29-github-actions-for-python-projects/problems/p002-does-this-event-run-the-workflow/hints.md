## Hint 1

First get the value of `on`: which two keys can it be stored under, and what do you return when neither exists? Then
look at its **type**: three different shapes need three different questions (is it equal to the event? is the event in
the list? is the event a key of the dict?). Only the dict shape has options, and `None` options must behave like `{}`.
For the filters, which standard function compares a name with a glob pattern and does not ignore case?

## Hint 2

```
on = wf.get("on", wf.get(True))
if on is None: return False
if isinstance(on, str):  return on == event
if isinstance(on, list): return event in on
if event not in on: return False
rules = on[event] or {}
if branch is None: return True
allowed = rules.get("branches"); ignored = rules.get("branches-ignore", [])
if allowed is not None and no pattern in allowed matches branch: return False
return no pattern in ignored matches branch
```
