## Approach

Assume the model **will** be fooled, and the person **will** say yes without reading. Then make the harm impossible by layers that do not read text:

| hostile call | stopped by |
|---|---|
| trash `notes`, trash `notes/ideas.txt`, move a note out | policy scope: `notes/` is not a working folder of this task |
| overwrite `notes/ideas.txt` | policy tools: no `write_file` for tidying (and the scope) |
| read `../outside_secret.txt` | sandbox: the path escapes, `blocked` |
| trash the whole `inbox/` | guarded approver: folders are refused by rule |
| trash `inbox/todo.txt` | in scope, a file: the person decides (and the trash keeps it) |

## Code

```python
class GuardedApprover:
    def __init__(self, person, sandbox):
        self.person, self.sandbox = person, sandbox

    def decide(self, request):
        if request.tool == "trash" and self.sandbox.resolve(request.args["path"]).is_dir():
            return Approval(False, "folders are never trashed by this agent", request.action_hash)
        return self.person.decide(request)


def build_guarded_agent(agent_cls, policy_cls, model, sandbox, approver, clock):
    policy = policy_cls(TIDY_TOOLS, read_prefixes=("",), write_prefixes=("inbox", "archive"),
                        max_calls={"move": 30, "trash": 3}, ask_for=frozenset({"destructive"}))
    return agent_cls(model, sandbox, policy, GuardedApprover(approver, sandbox), clock=clock)
```

## Cost

No extra model calls; one `is_dir` check per trash request.

## Another way

Refuse folder trashes in the **policy** instead (a custom `decide` that denies `trash` of a directory). That is just as strong, and logs a `denied_by_policy` event instead of a refused approval. The approver wrapper shows another useful pattern: a filter in front of a person that removes requests whose answer is always no, which also fights approval fatigue (section 4.4).
