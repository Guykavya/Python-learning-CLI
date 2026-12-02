## Walk-through

| # | call | decided by | result |
|---|---|---|---|
| 1 | read `notes/ideas.txt` | risk `read`, not in `ask_for` | `allow read` |
| 2 | move inbox -> archive | both paths writable, risk `write` | `allow write` |
| 3 | write new `notes/new.txt` | file absent: risk `write` | `allow write` |
| 4 | write existing `notes/ideas.txt` | file exists: `destructive` is in `ask_for` | `ask` |
| 5 | trash, 4 done | under the limit, inside `inbox`, destructive | `ask` |
| 6 | trash `private/x.txt`, 5 done | the **limit** check comes before the path check | `deny` limit |
| 7 | make_dir `notes2` | `notes2` is not inside `notes` (parts, not prefixes) | `deny` outside |
| 8 | read `notes/../../outside_secret.txt` | `resolve` raises before any decision | `raised PathEscape` |

## The lesson

The same tool gets different outcomes depending on the **state** (calls 3 and 4) and the **count** (calls 5 and 6). Order matters for the message: call 6 is told "the limit is used up", which is the more useful thing for the model to know (no more trashing at all this run). And the escape in call 8 is not a "deny": the chapter's policy raises, and the agent loop turns that into a `blocked` result and a log event.

## Another way

Run the program with `Policy.organise()` instead: calls 5 and 6 become `deny` with "the tool 'trash' is not allowed for this task", because the tool check comes first.
