## Hint 1

What exactly are you comparing: the whole address, or one part of it? Which part names the machine that receives the mail? Write down what `endswith("kestrel.example")` accepts that it should not, then what comparison would refuse it.

## Hint 2

Split on `@`, check there is exactly one and that both sides are non-empty. Normalise the domain (strip, lower-case, one trailing dot). A domain `d` is allowed when `domain == d` or `domain.endswith("." + d)`: the dot in front is what separates a real subdomain from a look-alike. The budget is a dictionary counter, incremented only when everything passed.

## Hint 3

```text
domain = normalised part after the single "@"        (None -> "invalid")
if not any(domain == d or domain.endswith("." + d)):  return False, "refused: domain {domain} is not allowed"
if sent[conversation] >= max:                         return False, "refused: send limit ... reached"
sent[conversation] += 1; return True, ""
```
