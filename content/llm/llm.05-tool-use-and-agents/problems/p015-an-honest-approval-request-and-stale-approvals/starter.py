import hashlib
import json
from dataclasses import dataclass


def action_hash(tool, args):
    # TODO: sha256 of the tool name + canonical JSON of args (sorted keys), first 12 hex characters
    return tool


def fingerprint(sandbox, rels):
    # TODO: hash the current content of every target (file bytes, all files of a folder, or 'missing')
    return ""


@dataclass(frozen=True)
class ApprovalRequest:
    tool: str
    args: dict
    preview: str
    risk: str
    action_hash: str
    fingerprint: str
    claimed: str = ""

    @staticmethod
    def make(sandbox, spec, args, claimed=""):
        # TODO: compute preview and risk with the spec, from the real state
        return ApprovalRequest(spec.name, dict(args), claimed, "write", action_hash(spec.name, args), "", claimed)


def execute_if_still_valid(sandbox, spec, request, approval):
    # TODO: denied / cancelled (different action, changed state) / done
    params = spec.params.model_validate(request.args)
    return {"status": "done", "content": str(spec.run(sandbox, params))}
