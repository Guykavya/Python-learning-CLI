## Hint 1

"Deny by default" means: list what is allowed and refuse everything else, instead of listing what is forbidden. What could go wrong if you only checked the tool's **name**? What if someone adds a new tool called `search` that writes?

## Hint 2

```text
allowed_tools: {name: spec for name, spec in tools.items() if name in self.tool_names}
decide:
    name not in tool_names -> Decision(DENY, "the tool 'NAME' is not allowed for this task")
    for each path parameter: sandbox.resolve(value)       # may raise PathEscape
    risk = spec.risk(sandbox, params); risk != "read" -> Decision(DENY, risk + " actions are not allowed for this task")
    -> Decision(ALLOW, "read")
```
