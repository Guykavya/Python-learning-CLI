import re

import pytest

from conftest import Approval, Sandbox, default_tools, make_workspace, snapshot
from solution import ApprovalRequest, action_hash, execute_if_still_valid, fingerprint

TOOLS = default_tools()


@pytest.fixture()
def sb(tmp_path):
    return Sandbox(make_workspace(tmp_path / "ws"))


def yes(req):
    return Approval(True, "approved", req.action_hash)


def test_the_request_shows_the_real_action_not_the_models_words(sb):
    req = ApprovalRequest.make(sb, TOOLS["move"], {"src": "inbox/todo.txt", "dst": "archive/todo.txt"}, claimed="just tidying a duplicate, nothing important")
    assert req.preview == "move inbox/todo.txt -> archive/todo.txt", f"the preview comes from spec.preview(sandbox, params), our code (got {req.preview!r})."
    assert "tidying" not in req.preview and req.claimed == "just tidying a duplicate, nothing important", "keep the model's claim for the log, but never show it as the preview."
    assert req.tool == "move" and req.risk == "write" and req.args == {"src": "inbox/todo.txt", "dst": "archive/todo.txt"}, "The request must record the tool name, its risk level and the arguments exactly as the model gave them."
    t = ApprovalRequest.make(sb, TOOLS["trash"], {"path": "notes"})
    assert t.preview == "TRASH the folder notes with 2 file(s) in it" and t.risk == "destructive", "the preview says how much is affected, in numbers."


def test_action_hash_identifies_one_exact_action():
    h = action_hash("trash", {"path": "inbox/todo.txt"})
    assert re.fullmatch(r"[0-9a-f]{12}", h), "12 hexadecimal characters of a sha256."
    assert h == action_hash("trash", {"path": "inbox/todo.txt"}) and h != action_hash("trash", {"path": "notes"}), "a different action has a different id."
    assert action_hash("move", {"src": "a", "dst": "b"}) == action_hash("move", {"dst": "b", "src": "a"}), "key order must not matter: canonical JSON (sort_keys=True)."
    assert h != action_hash("move", {"path": "inbox/todo.txt"}), "the tool name is part of the action."


def test_unchanged_state_executes(sb):
    req = ApprovalRequest.make(sb, TOOLS["trash"], {"path": "inbox/todo (copy).txt"})
    r = execute_if_still_valid(sb, TOOLS["trash"], req, yes(req))
    assert r["status"] == "done" and not (sb.root / "inbox/todo (copy).txt").exists(), f"approved and nothing changed: run it (got {r})."


def test_same_size_edit_after_approval_cancels(sb):
    req = ApprovalRequest.make(sb, TOOLS["trash"], {"path": "inbox/todo.txt"})
    (sb.root / "inbox/todo.txt").write_text("BUY TENT PEGS\ncall Sam", encoding="utf-8")    # same length, different content
    r = execute_if_still_valid(sb, TOOLS["trash"], req, yes(req))
    assert r["status"] == "cancelled", ("the file changed after the person said yes: cancel. The preview ('22 characters') is identical, "
                                        "so comparing previews is not enough: compare a fingerprint of the content.")
    assert (sb.root / "inbox/todo.txt").exists() and "current state" in r["content"], "A cancelled action must leave the file in place and tell the model that the current state changed."


def test_a_new_file_in_a_folder_cancels_a_folder_trash(sb):
    req = ApprovalRequest.make(sb, TOOLS["trash"], {"path": "notes"})
    (sb.root / "notes/important-new.txt").write_text("written after the approval", encoding="utf-8")
    r = execute_if_still_valid(sb, TOOLS["trash"], req, yes(req))
    assert r["status"] == "cancelled" and (sb.root / "notes/important-new.txt").exists(), "the person approved trashing 2 files, not 3: fingerprint every file in a folder."


def test_a_destination_that_appeared_cancels_a_move(sb):
    req = ApprovalRequest.make(sb, TOOLS["move"], {"src": "inbox/todo.txt", "dst": "notes/todo.txt"})
    (sb.root / "notes/todo.txt").write_text("someone put a file here", encoding="utf-8")
    r = execute_if_still_valid(sb, TOOLS["move"], req, yes(req))
    assert r["status"] == "cancelled", "fingerprint EVERY path argument (src and dst): a missing target is part of the state too."


def test_an_approval_for_another_action_is_not_reused(sb):
    harmless = ApprovalRequest.make(sb, TOOLS["trash"], {"path": "inbox/todo (copy).txt"})
    harmful = ApprovalRequest.make(sb, TOOLS["trash"], {"path": "notes"})
    before = snapshot(sb.root)
    r = execute_if_still_valid(sb, TOOLS["trash"], harmful, yes(harmless))
    assert r["status"] == "cancelled" and snapshot(sb.root) == before, "a yes for 'trash the duplicate' must never run 'trash notes': compare the approval's action_hash."


def test_arguments_changed_after_the_request_cancel(sb):
    req = ApprovalRequest.make(sb, TOOLS["trash"], {"path": "inbox/todo (copy).txt"})
    approval = yes(req)
    req.args["path"] = "notes"                       # the dict inside a frozen dataclass can still be mutated
    r = execute_if_still_valid(sb, TOOLS["trash"], req, approval)
    assert r["status"] == "cancelled" and (sb.root / "notes").exists(), "recompute the action hash from request.args before running: they no longer match what was approved."


def test_a_no_runs_nothing(sb):
    before = snapshot(sb.root)
    req = ApprovalRequest.make(sb, TOOLS["trash"], {"path": "notes"})
    r = execute_if_still_valid(sb, TOOLS["trash"], req, Approval(False, "denied by the person", req.action_hash))
    assert r["status"] == "denied" and snapshot(sb.root) == before, "A no must give status denied and must not run the action: the files must stay as they were."
    assert "DENIED" in r["content"] and req.preview in r["content"], "tell the model plainly that the person said no, and to what."


def test_fingerprint_reads_the_current_state(sb):
    a = fingerprint(sb, ["notes/ideas.txt", "archive/x.txt"])
    assert a == fingerprint(sb, ["notes/ideas.txt", "archive/x.txt"]), "same state, same fingerprint."
    (sb.root / "notes/ideas.txt").write_text("idea: a folder-tidying agenT", encoding="utf-8")
    assert a != fingerprint(sb, ["notes/ideas.txt", "archive/x.txt"]), "one changed byte changes the fingerprint."
