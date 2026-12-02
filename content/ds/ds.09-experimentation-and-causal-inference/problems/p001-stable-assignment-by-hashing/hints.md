## Hint 1

`hashlib.sha256(text.encode()).hexdigest()` is a 64-character hexadecimal string. How do you turn the first 12 characters into an integer, and then into a bucket number?

## Hint 2

```text
digest = sha256(f"{salt}:{user_id}".encode()).hexdigest()
bucket = int(digest[:12], 16) % n_buckets
arm = "treatment" if bucket(user, salt) < share * 1000 else "control"
```
