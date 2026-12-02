## Hint 1

What should the name of a stored file be, so that two files with the same bytes automatically get the same name? How do you turn
bytes into such a name?

## Hint 2

The hash is 64 characters long. Which part becomes the sub-folder and which part the file name? In `put`, when is it right to skip the
copy? In `get`, what must you check before copying?

## Hint 3

```text
put: h = sha256(bytes).hexdigest(); target = root/h[:2]/h[2:]
     if target does not exist: make its folder; copy the file there
     return h
get: source = root/h[:2]/h[2:]; if it does not exist: raise KeyError(message with h); copy source to dest
```
