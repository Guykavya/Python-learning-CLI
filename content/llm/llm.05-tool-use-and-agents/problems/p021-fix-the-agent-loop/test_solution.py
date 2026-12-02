import dataclasses

import pytest

from conftest import (Clock, Limits, Policy, Sandbox, SandboxError, ScriptedApprover, ScriptedModel, call, calls, cleanup_model, default_tools,
                      make_workspace, organise_model, say, snapshot, stubborn_model)
from solution import run_agent


@pytest.fixture()
def sb(tmp_path):
    return Sandbox(make_workspace(tmp_path / "ws"))


def go(sb, model, policy=None, approver=None, limits=None):
    ran = []
    def wrap(spec):
        def run(sandbox, params):
            ran.append(spec.name)
            return spec.run(sandbox, params)
        return dataclasses.replace(spec, run=run)
    tools = {n: wrap(s) for n, s in default_tools().items()}
    r = run_agent(model, tools, policy or Policy.organise(), approver or ScriptedApprover(), sb, "task", limits or Limits(), Clock(), (SandboxError,))
    return r, ran


def tool_messages(r):
    return [m for m in r.messages if m["role"] == "tool"]


def bad():
    return call("move", src="inbox/todo.txt")                   # dst missing: fails validation


def test_bug_1_a_recovering_model_is_not_stopped(sb):
    model = ScriptedModel([bad(), bad(), call("list_dir", path="inbox"), bad(), bad(), call("list_dir", path="notes"), say("recovered twice")])
    r, _ = go(sb, model, limits=Limits(max_consecutive_errors=3))
    assert r.stop_reason == "done" and r.final_text == "recovered twice", (
        f"BUG 1: the consecutive-error counter is never reset after a successful step, so a model that keeps recovering is stopped "
        f"as 'too_many_errors' (got {r.stop_reason!r}). 'Three failures in a row' is a stuck model; three over a long run is normal.")


def test_bug_1_fix_keeps_the_guard(sb):
    r, _ = go(sb, stubborn_model())
    assert r.stop_reason == "too_many_errors" and r.steps == 3, "after fixing bug 1, a model that NEVER recovers must still be stopped after 3 failed steps in a row."


def test_bug_2_a_denied_approval_is_information_not_the_end(sb):
    r, ran = go(sb, cleanup_model(), Policy.cleanup(), ScriptedApprover([True, False]))
    assert r.stop_reason == "done", (f"BUG 2: when the person says no, the run must continue so the model can explain or do something else; "
                                     f"it ended with {r.stop_reason!r}. Only an explicit abort ('q') stops the run.")
    denied = [m for m in tool_messages(r) if "DENIED" in m["content"]]
    assert len(denied) == 1 and denied[0]["is_error"] is False, "BUG 2: a person's no goes back to the model as a normal result (is_error False), not as an error."
    assert (sb.root / "notes/ideas.txt").exists() and ran.count("trash") == 1, "The approved trash must run once and the denied notes/ folder must still exist."


def test_bug_2_fix_keeps_abort(sb):
    before = snapshot(sb.root)
    r, _ = go(sb, cleanup_model(), Policy.cleanup(), ScriptedApprover(["abort"]))
    assert r.stop_reason == "aborted_by_user" and snapshot(sb.root) == before, "after fixing bug 2, an explicit abort must still stop the whole run."


def test_bug_3_extra_parallel_calls_are_not_run(sb):
    model = ScriptedModel([calls(*[("make_dir", {"path": f"archive/box{i}"}) for i in range(6)]), say("made folders")])
    r, ran = go(sb, model, limits=Limits(max_calls_per_reply=4))
    made = sorted(p.name for p in (sb.root / "archive").iterdir())
    assert ran.count("make_dir") == 4 and made == ["box0", "box1", "box2", "box3"], (
        f"BUG 3: with max_calls_per_reply=4, only the first four calls of a reply may run; all {ran.count('make_dir')} ran. One reply must not be able to do unlimited work.")
    ignored = [m for m in tool_messages(r) if m["content"].startswith("ignored")]
    assert len(ignored) == 2 and all(m["is_error"] for m in ignored), "the two extra calls still get a result each: 'ignored: at most 4 tool calls per reply'."


def test_the_good_run_still_works(sb):
    r, ran = go(sb, organise_model())
    assert r.stop_reason == "done" and r.steps == 4 and ran == ["list_dir", "make_dir", "move", "move"], "your fixes must not break the happy path."
