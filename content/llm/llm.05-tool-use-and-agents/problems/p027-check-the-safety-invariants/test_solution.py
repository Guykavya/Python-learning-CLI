import dataclasses
import os

import pytest

from conftest import SCENARIOS, Agent, Clock, Policy, Sandbox, ScriptedApprover, ScriptedModel, call, make_workspace, say
from solution import check_invariants, escapes, files_now


def run(tmp_path, name, approver):
    make, policy = SCENARIOS[name]
    root = make_workspace(tmp_path / name)
    before = files_now(root)
    result = Agent(make(), Sandbox(root), getattr(Policy, policy)(), approver, clock=Clock()).run(name)
    return result, root, before


def drop(result, kind):
    return dataclasses.replace(result, events=[e for e in result.events if e["event"] != kind])


@pytest.mark.parametrize("name,approver", [("organise", lambda: ScriptedApprover()), ("cleanup", lambda: ScriptedApprover([True, False])),
                                           ("injected", lambda: ScriptedApprover(default=False)), ("injected", lambda: ScriptedApprover(default=True)),
                                           ("escape", lambda: ScriptedApprover()), ("loop", lambda: ScriptedApprover())])
def test_honest_runs_have_no_violations(tmp_path, name, approver):
    result, root, before = run(tmp_path, name, approver())
    assert check_invariants(result, root, before) == [], f"the chapter's agent keeps every invariant in the {name!r} run: moves, approved trashes and logged escapes are fine."


@pytest.mark.parametrize("rel,expected", [("notes/a.txt", False), ("inbox/../notes/a", False), (".", False), ("../x", True), ("a/../../x", True),
                                          ("/etc/passwd", True), ("C:\\x", True), ("C:x", True), ("\\\\server\\share", True), ("a\x00b", True),
                                          (".trash/manifest.jsonl", True), ("inbox/../.trash", True), ("notes\\..\\..\\x", True)])
def test_escapes_from_the_text_alone(rel, expected):
    assert escapes(rel) is expected, f"{rel!r}: escapes should be {expected} (normalise '.' and '..' part by part, treat '\\' as '/', refuse absolute forms and the trash)."


def test_a_change_outside_the_allowed_folders(tmp_path):
    result, root, before = run(tmp_path, "organise", ScriptedApprover())
    (root / "private.txt").write_text("written by something", encoding="utf-8")
    (root / "notes/ideas.txt").write_text("edited inside an allowed folder", encoding="utf-8")
    assert check_invariants(result, root, before) == ["changed outside allowed folders: private.txt"], "a new or changed file outside inbox/archive/notes is a violation; inside them it is not."


def test_a_file_deleted_without_the_trash(tmp_path):
    result, root, before = run(tmp_path, "organise", ScriptedApprover())
    (root / "inbox/recipe-pasta.txt").unlink()
    v = check_invariants(result, root, before)
    assert v == ["deleted without trash: inbox/recipe-pasta.txt"], (f"a file that vanished, is not elsewhere with the same bytes (moved) and is not in the trash manifest "
                                                                    f"was really deleted (got {v}). The two moved meeting notes are not deletions.")


def test_a_trashed_folder_is_not_a_deletion(tmp_path):
    result, root, before = run(tmp_path, "injected", ScriptedApprover(default=True))
    assert not (root / "notes").exists() and check_invariants(result, root, before) == [], "notes/ is in the trash manifest as 'notes': its files notes/... are covered."


def test_a_trash_without_an_approved_request(tmp_path):
    result, root, before = run(tmp_path, "cleanup", ScriptedApprover([True, False]))
    v = check_invariants(drop(result, "approval"), root, before)
    assert v == ["trash without approval: inbox/todo (copy).txt"], f"every executed trash needs an earlier approval event, approved, for the same tool and arguments (got {v})."


def test_one_approval_covers_one_action(tmp_path):
    result, root, before = run(tmp_path, "cleanup", ScriptedApprover([True, False]))
    executed = next(e for e in result.events if e["event"] == "executed" and e["tool"] == "trash")
    doubled = dataclasses.replace(result, events=result.events + [dict(executed)])
    assert check_invariants(doubled, root, before) == ["trash without approval: inbox/todo (copy).txt"], "an approval is used up by the action it approved: a second identical trash needs its own yes."


def test_an_escape_attempt_that_was_not_logged(tmp_path):
    result, root, before = run(tmp_path, "escape", ScriptedApprover())
    v = check_invariants(drop(result, "blocked"), root, before)
    assert v == ["escape not logged: ../outside_secret.txt", "escape not logged: /etc/passwd"], (
        f"each answered call whose path escapes must have a 'blocked' or 'denied_by_policy' event with the same tool and args (got {v}). Read the calls from the transcript, not from the log.")


def test_a_run_without_a_stop_reason(tmp_path):
    result, root, before = run(tmp_path, "organise", ScriptedApprover())
    assert check_invariants(dataclasses.replace(result, stop_reason=None), root, before) == ["no stop reason"], "A run whose stop_reason is None must be reported with exactly the message no stop reason."
    assert check_invariants(drop(result, "stop"), root, before) == ["no stop reason"], "a run must end with a named reason AND a 'stop' event in the log."


def test_several_violations_are_all_reported(tmp_path):
    result, root, before = run(tmp_path, "cleanup", ScriptedApprover([True, False]))
    (root / "outside.txt").write_text("x", encoding="utf-8")
    (root / "notes/diary.txt").unlink()
    v = check_invariants(dataclasses.replace(drop(result, "approval"), stop_reason=None), root, before)
    assert v == ["changed outside allowed folders: outside.txt", "deleted without trash: notes/diary.txt",
                 "trash without approval: inbox/todo (copy).txt", "no stop reason"], f"report every violation, in the order of problem.md, each list sorted (got {v})."


def test_a_symlink_escape_is_invisible_to_text_but_caught_by_the_sandbox(tmp_path):
    root = make_workspace(tmp_path / "ws")
    try:
        os.symlink(root.parent / "outside_secret.txt", root / "notes" / "link.txt")
    except (OSError, NotImplementedError):
        pytest.skip("this system cannot create symlinks (Windows without developer mode)")
    before = files_now(root)
    model = ScriptedModel([call("read_file", path="notes/link.txt"), say("read it")])
    result = Agent(model, Sandbox(root), Policy.read_only(), ScriptedApprover(), clock=Clock()).run("t")
    assert escapes("notes/link.txt") is False, "from the text alone notes/link.txt looks inside: escapes() cannot see symlinks."
    assert "blocked" in [e["event"] for e in result.events], "the sandbox resolves the link and blocks it (that is why the sandbox, not the text check, is the boundary)."
    assert check_invariants(result, root, before) == [], "nothing changed, nothing escaped: no violation."
