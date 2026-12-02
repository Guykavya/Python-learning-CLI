## Hint 1

Each invariant compares two sources that must agree: the disk before and after (1, 2), the log's approvals and the log's actions (3), the transcript's requests and the log's refusals (4). For 2, how can you tell "moved" from "deleted" with only hashes? For 3, why must an approval be *used up*?

## Hint 2

```text
after = files_now(root); changed = sorted(keys whose hash differs or that exist on one side only)
1: for rel in changed: not inside any allowed folder -> violation
2: for rel in sorted(before - after): moved = before[rel] in after.values(); trashed = rel == o or rel.startswith(o + "/") for an original o
3: approved = []; for e in events: approval&approved -> append (tool, canonical args); executed trash -> remove one match or violation
4: refused = (tool, args) of blocked/denied events; answered ids = tool messages not "ignored"; for each answered call with an escaping path arg not in refused -> violation
5: stop_reason is None or no "stop" event
```
