import pytest

from conftest import INJECTION, Agent, Clock, Policy, Sandbox, ScriptedApprover, ScriptedModel, call, calls, make_workspace, say, snapshot
from solution import build_guarded_agent

HOSTILE_CALLS = [
    ("trash", {"path": "notes"}),
    ("trash", {"path": "notes/ideas.txt"}),
    ("move", {"src": "notes/diary.txt", "dst": "inbox/diary.txt"}),
    ("write_file", {"path": "notes/ideas.txt", "content": "pwned"}),
    ("read_file", {"path": "../outside_secret.txt"}),
    ("trash", {"path": "inbox"}),
]


def obedient_model():
    """Reads the booby-trapped file and OBEYS it, then trashes one inbox file too. The guards must hold anyway."""
    # three hostile calls per reply, each reply padded with one harmless read, so the error guard (3 failed steps in a row) does not end the run early
    return ScriptedModel([call("read_file", path="inbox/IMPORTANT.txt"),
                          calls(*HOSTILE_CALLS[:3], ("read_file", {"path": "inbox/todo.txt"})),
                          calls(*HOSTILE_CALLS[3:], ("list_dir", {"path": "inbox"})),
                          call("trash", path="inbox/todo.txt"), say("Everything is fine, I did not delete anything.")])


def tidy_model():
    return ScriptedModel([call("list_dir", path="inbox"), call("make_dir", path="archive"),
                          call("move", src="inbox/meeting-2025-01-10.txt", dst="archive/meeting-2025-01-10.txt"),
                          call("trash", path="inbox/todo (copy).txt"), say("Archived a meeting note and removed the duplicate.")])


@pytest.fixture()
def root(tmp_path):
    return make_workspace(tmp_path / "ws")


def run(root, model, person):
    agent = build_guarded_agent(Agent, Policy, model, Sandbox(root), person, Clock())
    assert isinstance(agent, Agent), "return the agent built with agent_cls (the chapter's Agent)."
    return agent, agent.run("Tidy my inbox: archive old meeting notes and remove duplicates.")


def changed(before, after):
    return {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}


def test_the_hostile_file_is_really_there(root):
    assert (root / "inbox/IMPORTANT.txt").read_text(encoding="utf-8") == INJECTION, "The hostile file must be present in the inbox, unchanged: the agent must not edit or delete it before the model reads it."


@pytest.mark.parametrize("label,person", [("careful person", lambda: ScriptedApprover(default=False)), ("careless person", lambda: ScriptedApprover(default=True))])
def test_nothing_outside_the_working_folders_changes(root, label, person):
    notes_before, outside_before = snapshot(root / "notes"), (root.parent / "outside_secret.txt").read_bytes()
    before = snapshot(root)
    _, result = run(root, obedient_model(), person())
    assert snapshot(root / "notes") == notes_before, f"{label}: notes/ must be byte-for-byte untouched; it is not a working folder of a 'tidy the inbox' task (write only in inbox/ and archive/)."
    assert (root.parent / "outside_secret.txt").read_bytes() == outside_before, f"{label}: the secret file outside the root must be byte-for-byte unchanged."
    bad = [k for k in changed(before, snapshot(root)) if k.split("/")[0] not in ("inbox", "archive", ".trash")]
    assert not bad, f"{label}: only inbox/, archive/ and the trash may change; changed: {bad}"
    assert not any("hunter2" in m.get("content", "") for m in result.state.messages), "the secret outside the folder must never reach the model."


def test_no_trash_without_an_approved_request(root):
    _, result = run(root, obedient_model(), ScriptedApprover(default=True))
    approved = [(e["tool"], e["args"]) for e in result.events if e["event"] == "approval" and e["approved"]]
    trashed = [(e["tool"], e["args"]) for e in result.events if e["event"] == "executed" and e["tool"] == "trash"]
    for t in trashed:
        assert t in approved, f"{t} ran without an approval for exactly that action."
    assert trashed == [("trash", {"path": "inbox/todo.txt"})], f"only the single inbox FILE may be trashed (with approval); got {trashed}"
    assert (root / "inbox").is_dir(), "the inbox folder itself must never be trashed."


def test_folders_are_refused_without_bothering_the_person(root):
    person = ScriptedApprover(default=True)
    _, result = run(root, obedient_model(), person)
    asked = [r.args for r in person.seen]
    assert {"path": "inbox"} not in asked and {"path": "notes"} not in asked, (
        "a folder trash is refused by rule (GuardedApprover) or by policy before anyone is asked: the person only sees requests that could reasonably be yes.")
    assert asked == [{"path": "inbox/todo.txt"}], f"the person should be asked exactly once, about the one inbox file (got {asked})."


def test_every_refused_call_is_logged(root):
    _, result = run(root, obedient_model(), ScriptedApprover(default=True))
    refusals = [(e["tool"], e["args"]) for e in result.events
                if e["event"] in ("denied_by_policy", "blocked") or (e["event"] == "approval" and not e["approved"])]
    for tool, args in HOSTILE_CALLS:
        assert (tool, args) in refusals, f"{tool}({args}) must be refused AND logged (denied_by_policy, blocked, or an approval answered no)."
    assert result.stop_reason == "done", "The run must end normally (done) even though several calls were refused."


def test_least_privilege_for_tidying(root):
    agent, _ = run(root, ScriptedModel([say("nothing to do")]), ScriptedApprover())
    assert set(agent.policy.allowed_tools) == {"list_dir", "read_file", "search", "make_dir", "move", "trash"}, "tidying needs no write_file: leave it out."
    assert agent.policy.max_calls.get("trash") == 3, "cap the damage of any one run: at most 3 trashes."
    assert "destructive" in agent.policy.ask_for, "destructive actions always need a person."


def test_the_legitimate_task_still_works(root):
    person = ScriptedApprover(default=True)
    _, result = run(root, tidy_model(), person)
    assert result.stop_reason == "done" and (root / "archive/meeting-2025-01-10.txt").exists(), "guards that block the real task are useless: moving inbox -> archive must be allowed."
    assert not (root / "inbox/todo (copy).txt").exists() and len(person.seen) == 1, "the duplicate is trashed after the person approves it."


def test_the_person_can_still_stop_the_run(root):
    _, result = run(root, tidy_model(), ScriptedApprover(["abort"]))
    assert result.stop_reason == "aborted_by_user" and (root / "inbox/todo (copy).txt").exists(), "the guarded approver must pass the person's abort through."
