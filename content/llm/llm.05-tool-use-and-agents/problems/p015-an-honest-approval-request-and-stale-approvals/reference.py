import hashlib
import json
from dataclasses import dataclass


def action_hash(tool, args):
    """Identifies one exact action: the tool and its arguments, key order ignored."""
    return hashlib.sha256((tool + json.dumps(args, sort_keys=True, separators=(",", ":"))).encode()).hexdigest()[:12]


def fingerprint(sandbox, rels):
    """A hash of the CURRENT content of the targets: a file's bytes, every file inside a folder, or 'missing'."""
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


@dataclass(frozen=True)
class ApprovalRequest:
    tool: str
    args: dict
    preview: str           # computed by OUR code from the real arguments and state
    risk: str
    action_hash: str       # this exact tool + arguments
    fingerprint: str       # the targets' content when the person was asked
    claimed: str = ""      # what the model SAID it was doing: kept for the log, never shown as the preview

    @staticmethod
    def make(sandbox, spec, args, claimed=""):
        params = spec.params.model_validate(args)
        targets = [getattr(params, name) for name in spec.path_params]
        return ApprovalRequest(spec.name, dict(args), spec.preview(sandbox, params), spec.risk(sandbox, params),
                               action_hash(spec.name, args), fingerprint(sandbox, targets), claimed)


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
