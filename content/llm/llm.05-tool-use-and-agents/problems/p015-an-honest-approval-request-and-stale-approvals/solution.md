## Approach

Remember **what was shown** (the preview), **which action** (a hash of tool and canonical arguments) and **the state it was about** (a content fingerprint), then compare all three at the moment of execution. This is the classic time-of-check-to-time-of-use defence: whatever was checked is checked again right before use, and any difference cancels. A cancel is cheap (the model may ask again with a fresh preview); acting on stale approval is not.

## Code

```python
def action_hash(tool, args):
    return hashlib.sha256((tool + json.dumps(args, sort_keys=True, separators=(",", ":"))).encode()).hexdigest()[:12]


def fingerprint(sandbox, rels):
    h = hashlib.sha256()
    for rel in rels:
        p = sandbox.resolve(rel)
        h.update(f"\n{rel}\n".encode())
        if p.is_file():
            h.update(b"file:" + p.read_bytes())
        elif p.is_dir():
            for f in sorted(x for x in p.rglob("*") if x.is_file()):
                h.update(f"\n{f.relative_to(p).as_posix()}:".encode() + f.read_bytes())
        else:
            h.update(b"missing")
    return h.hexdigest()


def execute_if_still_valid(sandbox, spec, request, approval):
    if not approval.approved:
        return {"status": "denied", "content": f"the person DENIED this action ({request.preview}). Do not retry it."}
    if approval.action_hash != request.action_hash or action_hash(request.tool, request.args) != request.action_hash or spec.name != request.tool:
        return {"status": "cancelled", "content": "cancelled: this approval was given for a different action"}
    params = spec.params.model_validate(request.args)
    targets = [getattr(params, name) for name in spec.path_params]
    if fingerprint(sandbox, targets) != request.fingerprint:
        return {"status": "cancelled", "content": "cancelled: the approval does not match the current state; ask again if you still want this"}
    return {"status": "done", "content": str(spec.run(sandbox, params))}
```

`ApprovalRequest.make` is in `reference.py`: validate, preview, risk, hash, fingerprint.

## Cost

The fingerprint reads every target's bytes twice (at question time and at run time): `O(size of the targets)`. For a big folder, a cheaper fingerprint uses each file's size and modification time.

## Another way

Store the fingerprint inside the approval itself and make `Approval` carry an expiry time (a virtual clock in tests): an approval older than, say, five minutes is stale whatever the files say. Real systems also bind the approval to one person and one run.
