## Hint 1

Why would `hash("churn-canary-1:42")` give a different number tomorrow, after a restart? Which module of the standard library gives
the same digest on every machine?

## Hint 2

`hashlib.sha256(text_bytes).hexdigest()` is a 64-character string. How do you turn its first 8 characters into an integer (the
`int` function has a second argument), and which operator brings it into the range 0 to 99?

## Hint 3

```text
text = salt + ":" + str(customer_id), encoded as UTF-8
digest = sha256(text).hexdigest()
return int(digest[:8], 16) % 100
```
