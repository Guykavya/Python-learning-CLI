## Hint 1

You cannot compare the text, so what can you compare? Think of one tuple per version. For the release part, which
type compares `10` and `2` correctly? And when a part is missing (no pre-release, no post-release, no dev), which
number should stand in its place so that the version lands in the right spot of the order? A final release must
come after `rc1`; a dev-only release must come before `a1`.

## Hint 2

```
PATTERN = regex with groups: release, pre, pre_n, post, dev      (use re.match on the lower-cased, stripped text)
no match                   -> raise ValueError
release = [int(p) for p in release.split(".")]; pop trailing 0 while len > 1
pre_key  = (rank of a/b/rc, number)  if pre
           (-1, 0)                   if only dev (no pre, no post)
           (3, 0)                    otherwise  (final or post)
post_key = -1 if no post else the number
dev_key  = infinity if no dev else the number
return (tuple(release), pre_key, post_key, dev_key)
```
