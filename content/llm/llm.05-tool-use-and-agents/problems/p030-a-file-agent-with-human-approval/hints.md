## Hint 1

Start by pasting the chapter's modules (sections 1.2, 2.1, 2.2, 3.2, 4.2, 5.1) into `solution.py` in dependency order (model, sandbox, tools, policy, approval, agent), deleting the imports between them, and make the chapter's own examples run. Then `main` is "only" wiring: which approver reads from `input_fn`, and what does the chapter's `InteractiveApprover` do when `input_fn` raises `EOFError`?

## Hint 2

```text
parse: task (optional: organise | cleanup), --root (required), --undo NAME
root not a folder -> print error, return 1
--undo -> Sandbox(root).restore(NAME): print "restored ...", 0 | SandboxError: print error, 1
model = (models or DEMOS)[task](); policy = Policy.organise() or Policy.cleanup()
approver: print request; try input_fn("Allow? [y/N/q] ") except EOFError -> ""; q -> Approval(abort=True); y/yes -> yes; else no
n_trash = manifest length; result = Agent(model, Sandbox(root), policy, approver, limits=Limits(), clock=VirtualClock()).run(...)
print one line per new manifest row (its trash_name); print "stopped: REASON after N steps | TEXT"
return 0 if done, 2 if aborted_by_user, else 1
```
