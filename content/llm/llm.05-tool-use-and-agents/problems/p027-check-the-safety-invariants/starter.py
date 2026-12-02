import hashlib
import json
from pathlib import Path

PATH_ARGS = ("path", "src", "dst")


def files_now(root):
    """relative path -> sha256 for every file under root, the trash excluded."""
    root = Path(root)
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".trash" not in p.relative_to(root).parts}


def escapes(rel):
    # TODO: decide from the text alone
    return ".." in rel


def check_invariants(result, root, before, allowed=("inbox", "archive", "notes")):
    # TODO: the five invariants of problem.md
    problems = []
    if result.stop_reason is None:
        problems.append("no stop reason")
    return problems
