## Hint 1

Go through the hostile calls one by one and name the layer that should stop each: which are outside the folders a tidy-up needs (policy scope)? Which tool does tidying not need at all (policy tools)? Which one is inside the scope but still harmful (a whole folder in the trash), and why is a careless person not a reliable layer for it?

## Hint 2

```text
policy = policy_cls(frozenset({list_dir, read_file, search, make_dir, move, trash}), read_prefixes=("",),
                    write_prefixes=("inbox", "archive"), max_calls={"move": 30, "trash": 3}, ask_for=frozenset({"destructive"}))
GuardedApprover.decide(req):
    if req.tool == "trash" and sandbox.resolve(req.args["path"]).is_dir(): return Approval(False, "...", req.action_hash)
    return person.decide(req)
return agent_cls(model, sandbox, policy, GuardedApprover(approver, sandbox), clock=clock)
```
