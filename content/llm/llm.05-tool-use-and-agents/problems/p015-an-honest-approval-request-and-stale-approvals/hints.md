## Hint 1

Between "the person sees the preview" and "the action runs", what can change? List them: the file's content, the files inside a folder, whether the destination exists, and the request object itself. For each, what would you have to remember at question time to notice the change at run time?

## Hint 2

```text
make: params = validate(args); targets = [getattr(params, n) for n in spec.path_params]
      return ApprovalRequest(name, dict(args), spec.preview(...), spec.risk(...), action_hash(name, args), fingerprint(sb, targets), claimed)
execute: not approved -> denied
         approval.action_hash != request.action_hash or action_hash(request.tool, request.args) != request.action_hash -> cancelled
         fingerprint(sb, targets now) != request.fingerprint -> cancelled
         else run -> done
fingerprint: h = sha256(); for rel: h.update(rel); file -> bytes; folder -> each file's name + bytes (sorted); else "missing"
```
