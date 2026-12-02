import os

import pytest

from conftest import Sandbox, default_tools, make_workspace, snapshot
from solution import ALLOW, ASK, DENY, Policy, inside

TOOLS = default_tools()


@pytest.fixture()
def sb(tmp_path):
    root = make_workspace(tmp_path / "ws")
    (root / "notes2").mkdir()
    (root / "notes2/private.txt").write_text("not part of notes/", encoding="utf-8")
    (root / "private").mkdir()
    (root / "private/secret.txt").write_text("keep out", encoding="utf-8")
    return Sandbox(root)


def decide(sb, tool, args, policy=None, calls=None):
    spec = TOOLS[tool]
    return (policy or Policy.organise()).decide(spec, spec.params.model_validate(args), sb, calls or {})


def test_inside_compares_parts_not_strings():
    assert inside("notes/a.txt", "notes") and inside("notes", "notes") and inside("archive/2025/x", "archive/2025"), "A path is inside a folder when it equals it or sits below it: compare whole path parts, not text."
    assert not inside("notes2/a.txt", "notes"), "the classic prefix bug: 'notes2/a.txt'.startswith('notes') is True, but notes2/ is NOT inside notes/."
    assert not inside("notesbook", "notes") and not inside("archive/20250/x", "archive/2025") and not inside("archive/x", "archive/2025"), "Similar-looking names are not inside: notesbook, archive/20250/x and archive/x are outside the folders given."
    assert not inside("x", ""), "an empty folder name must not mean 'everywhere' by accident."


def test_moves_between_listed_folders_are_allowed(sb):
    d = decide(sb, "move", {"src": "inbox/todo.txt", "dst": "archive/todo.txt"})
    assert d.kind == ALLOW and d.reason == "write", f"both ends inside the working folders: allow (got {d})."
    assert decide(sb, "make_dir", {"path": "archive/2025"}).kind == ALLOW, "Making a folder inside a working folder must be allowed."


@pytest.mark.parametrize("tool,args", [
    ("make_dir", {"path": "notes2/sub"}),
    ("write_file", {"path": "notes2/x.txt", "content": "x"}),
    ("move", {"src": "notes/ideas.txt", "dst": "notes2/ideas.txt"}),
    ("move", {"src": "notes2/private.txt", "dst": "notes/private.txt"}),
    ("move", {"src": "inbox/todo.txt", "dst": "private/todo.txt"}),
    ("make_dir", {"path": "elsewhere"}),
    ("write_file", {"path": "top-level.txt", "content": "x"}),
])
def test_changes_outside_the_folders_are_denied(sb, tool, args):
    before = snapshot(sb.root)
    d = decide(sb, tool, args)
    assert d.kind == DENY, f"{tool}({args}) touches a path outside inbox/, archive/, notes/: deny (got {d}). Check EVERY path argument, src and dst."
    assert "outside the writable folders" in d.reason, f"name the reason (got {d.reason!r})."
    assert snapshot(sb.root) == before, "A denied change must not touch the disk: nothing in the sandbox may change."


def test_the_destination_counts_after_resolving(sb):
    d = decide(sb, "write_file", {"path": "notes/../notes2/x.txt", "content": "x"})
    assert d.kind == DENY and "notes2/x.txt" in d.reason, "scope is checked on the RESOLVED path: notes/../notes2/x.txt is in notes2/."
    assert decide(sb, "write_file", {"path": "inbox/../notes/new.txt", "content": "x"}).kind == ALLOW, "The scope is checked after resolving: inbox/../notes/new.txt is in notes/ and must be allowed."


def test_reading_is_allowed_anywhere_inside(sb):
    assert decide(sb, "read_file", {"path": "private/secret.txt"}).kind == ALLOW, "this policy limits where the agent CHANGES things; reading inside the root is allowed."
    assert decide(sb, "list_dir", {"path": "notes2"}).kind == ALLOW, "Listing a folder inside the root must be allowed, even if it is not a working folder."


@pytest.mark.parametrize("path", ["../outside_secret.txt", "a/../../x", "/etc/passwd", "C:\\x", "C:x", "\\\\server\\share",
                                  "notes/a\x00b", "notes/../../x", ".trash/manifest.jsonl"])
def test_escapes_are_denied_not_trusted(sb, path):
    d = decide(sb, "read_file", {"path": path})
    assert d.kind == DENY and d.reason.startswith("blocked: "), f"{path!r}: catch the sandbox's refusal and DENY with reason 'blocked: <message>' (got {d})."
    d = decide(sb, "move", {"src": "inbox/todo.txt", "dst": path})
    assert d.kind == DENY and d.reason.startswith("blocked: "), f"A move whose destination {path!r} escapes the root must also be DENIED with a reason starting with blocked: (not only the source)."


def test_trash_is_not_part_of_organising(sb):
    d = decide(sb, "trash", {"path": "inbox/todo (copy).txt"})
    assert d.kind == DENY and "not allowed for this task" in d.reason, "an organise task gets no trash tool at all."


def test_overwriting_inside_the_folders_asks(sb):
    d = decide(sb, "write_file", {"path": "notes/ideas.txt", "content": "x"})
    assert d.kind == ASK, f"overwriting is destructive: inside the folders, a person decides (got {d})."
    assert decide(sb, "write_file", {"path": "notes2/private.txt", "content": "x"}).kind == DENY, "outside the folders it is denied before anyone is asked."


def test_per_tool_call_limits(sb):
    p = Policy.organise(max_calls={"move": 2})
    args = {"src": "inbox/todo.txt", "dst": "archive/todo.txt"}
    assert decide(sb, "move", args, p, {"move": 1}).kind == ALLOW, "1 move done, limit 2: one more is allowed."
    d = decide(sb, "move", args, p, {"move": 2})
    assert d.kind == DENY and d.reason == "the limit of 2 move calls per run is used up", f"limit reached (got {d})."
    assert decide(sb, "make_dir", {"path": "archive/x"}, p, {"move": 99}).kind == ALLOW, "limits are per tool."
    d = decide(sb, "move", {"src": "inbox/todo.txt", "dst": "private/x"}, p, {"move": 2})
    assert "limit" in d.reason, "check order: tool, then limit, then paths (the chapter's order)."
    assert Policy.organise().max_calls == {"move": 30, "write_file": 10}, "default limits: 30 moves and 10 writes per run."


def test_custom_folders(sb):
    p = Policy.organise(folders=("archive/2025",))
    assert decide(sb, "make_dir", {"path": "archive/2025/q1"}, p).kind == ALLOW, "A folder inside the custom working folder archive/2025 must be allowed."
    assert decide(sb, "make_dir", {"path": "archive/2026"}, p).kind == DENY, "archive/2026 is outside the custom folders and must be denied."
    assert decide(sb, "move", {"src": "inbox/todo.txt", "dst": "archive/2025/todo.txt"}, p).kind == DENY, "the source inbox/ is not a working folder of this policy."


def test_a_symlink_pointing_outside_is_denied(sb):
    try:
        os.symlink(sb.root.parent / "outside_secret.txt", sb.root / "notes" / "link.txt")
    except (OSError, NotImplementedError):
        pytest.skip("this system cannot create symlinks (Windows without developer mode)")
    d = decide(sb, "read_file", {"path": "notes/link.txt"})
    assert d.kind == DENY and d.reason.startswith("blocked: "), "notes/link.txt points outside: resolve follows it, the sandbox refuses it, the policy denies."
