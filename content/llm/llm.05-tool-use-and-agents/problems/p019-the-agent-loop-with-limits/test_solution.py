import dataclasses

import pytest

from conftest import (Clock, Limits, ModelReply, Policy, Sandbox, SandboxError, ScriptedApprover, ScriptedModel, call, calls, cleanup_model,
                      confused_model, default_tools, endless_model, escape_model, looping_model, make_workspace, organise_model, say,
                      slow_model, snapshot, stubborn_model)
from solution import RunResult, run_agent

REASONS = {"done", "max_steps", "deadline", "token_budget", "loop_detected", "too_many_errors", "aborted_by_user", "model_failed"}


@pytest.fixture()
def sb(tmp_path):
    return Sandbox(make_workspace(tmp_path / "ws"))


def spied_tools():
    """The chapter's tools, with a counter of how many times each one really ran."""
    ran = []
    def wrap(spec):
        def run(sandbox, params):
            ran.append(spec.name)
            return spec.run(sandbox, params)
        return dataclasses.replace(spec, run=run)
    return {n: wrap(s) for n, s in default_tools().items()}, ran


def go(sb, model, policy=None, approver=None, limits=None, tools=None, clock=None):
    tools, ran = (tools, []) if tools else spied_tools()
    r = run_agent(model, tools, policy or Policy.organise(), approver or ScriptedApprover(), sb, "task", limits or Limits(), clock or Clock(), (SandboxError,))
    assert isinstance(r, RunResult) and r.stop_reason in REASONS, f"every run ends with one of the named stop reasons (got {r.stop_reason!r})."
    return r, ran


def tool_messages(r):
    return [m for m in r.messages if m["role"] == "tool"]


def test_a_good_run(sb):
    r, ran = go(sb, organise_model())
    assert r.stop_reason == "done" and r.steps == 4, f"list, make_dir, two moves in one reply, answer: 4 model calls (got {r.stop_reason}, {r.steps})."
    assert r.final_text.startswith("I moved the two meeting notes"), "final_text is the text of the reply that had no tool call."
    assert ran == ["list_dir", "make_dir", "move", "move"] and (sb.root / "archive/meetings/meeting-2025-01-10.txt").exists(), "The tools must run in the order the model asked for, and the moved file must exist in its new folder."


def test_the_transcript_pairs_every_result_with_its_call(sb):
    r, _ = go(sb, organise_model())
    roles = [m["role"] for m in r.messages]
    assert roles == ["user", "assistant", "tool", "assistant", "tool", "assistant", "tool", "tool", "assistant"], f"append the assistant reply, then one tool message per call (got {roles})."
    for i, m in enumerate(r.messages):
        if m["role"] == "tool":
            j = max(k for k in range(i) if r.messages[k]["role"] == "assistant")
            assert m["tool_call_id"] in [c["id"] for c in r.messages[j]["tool_calls"]], "each tool message carries the id of the call it answers."
            assert set(m) >= {"tool_call_id", "name", "content", "is_error"}, "Each tool message must have the keys tool_call_id, name, content and is_error."


def test_the_model_is_shown_only_allowed_tools(sb):
    seen = {}
    def spy(messages, tools, system=""):
        seen["names"] = sorted(t["name"] for t in tools)
        return say("ok")
    go(sb, spy, policy=Policy.read_only())
    assert seen["names"] == ["list_dir", "read_file", "search"], "filter the specs by policy.allowed_tools: the model cannot ask for what it was never shown."


def test_step_limit(sb):
    model = endless_model()
    r, _ = go(sb, model, limits=Limits(max_steps=5))
    assert r.stop_reason == "max_steps" and r.steps == 5 and len(model.seen) == 5, "the endless model never repeats itself exactly: only the step limit stops it, after exactly max_steps calls."


def test_token_budget_is_checked_before_the_call(sb):
    model = endless_model()
    r, _ = go(sb, model, limits=Limits(max_tokens=1))
    assert r.stop_reason == "token_budget" and r.steps == 1 and len(model.seen) == 1, "after one step the budget of 1 token is spent: the guard runs BEFORE the next model call."


def test_token_count_follows_the_formula(sb):
    r, _ = go(sb, ScriptedModel([say("hi")]))
    from solution import estimate_tokens
    expected = estimate_tokens([{"role": "user", "content": "task"}]) + estimate_tokens(["hi", []])
    assert r.tokens == expected, f"tokens per step = estimate(messages sent) + estimate([reply.text, [(name, args) ...]]) (expected {expected}, got {r.tokens})."


def test_deadline_uses_the_virtual_clock(sb):
    clock = Clock()
    r, _ = go(sb, slow_model(25), limits=Limits(deadline_s=60, max_steps=50, max_repeats=99), clock=clock)
    assert r.stop_reason == "deadline" and r.steps == 3, "25 s per reply: 50 s after two steps (< 60, call again), 75 s after three (stop). Sleep each reply's latency_s on the clock."
    assert clock.time() == 75.0, "never use real time: advance the injected clock."


def test_repeats_stop_before_running(sb):
    r, ran = go(sb, looping_model())
    assert r.stop_reason == "loop_detected" and r.steps == 3, "the third identical list_dir stops the run (max_repeats=3)."
    assert ran == ["list_dir", "list_dir"], "the Nth identical call is refused BEFORE it runs."


def test_errors_in_a_row_stop_but_a_success_resets(sb):
    r, _ = go(sb, stubborn_model())
    assert r.stop_reason == "too_many_errors" and r.steps == 3, "three steps in a row where every call failed: stop."
    r, _ = go(sb, confused_model())
    assert r.stop_reason == "done", "two errors, then a success: the counter resets and the model finishes."
    errors = [m["content"] for m in tool_messages(r) if m["is_error"]]
    assert errors[0].startswith("unknown tool 'send_email'") and "list_dir" in errors[0], "an unknown tool is a result that lists what IS available."
    assert errors[1] == "invalid arguments for move: dst: Field required", f"bad arguments name the field (got {errors[1]!r})."


def test_extra_calls_in_one_reply_are_ignored(sb):
    model = ScriptedModel([calls(*[("search", {"text": f"t{i}"}) for i in range(6)]), say("done")])
    r, ran = go(sb, model)
    assert ran == ["search"] * 4, "max_calls_per_reply=4: run the first four calls only."
    ignored = [m for m in tool_messages(r) if m["content"].startswith("ignored")]
    assert len(ignored) == 2 and all(m["is_error"] for m in ignored), "the two extra calls still get a result each ('ignored: ...'), so every call is answered."


def test_approvals_yes_and_no(sb):
    ap = ScriptedApprover([True, False])
    r, ran = go(sb, cleanup_model(), Policy.cleanup(), ap)
    assert r.stop_reason == "done" and ran.count("trash") == 1, "first trash approved and run; second denied and not run."
    assert not (sb.root / "inbox/todo (copy).txt").exists() and (sb.root / "notes/ideas.txt").exists(), "The approved trash must really remove the duplicate, and the denied trash of notes must leave notes/ideas.txt in place."
    assert ap.seen[1].preview == "TRASH the folder notes with 2 file(s) in it" and len(ap.seen[0].action_hash) == 12, "the person is shown spec.preview(...) and a 12-character action hash."
    denied = [m for m in tool_messages(r) if "DENIED" in m["content"]]
    assert len(denied) == 1 and denied[0]["is_error"] is False, "a person's no is information for the model, not an error, and the run continues."


def test_the_person_can_stop_the_run(sb):
    before = snapshot(sb.root)
    r, ran = go(sb, cleanup_model(), Policy.cleanup(), ScriptedApprover(["abort"]))
    assert r.stop_reason == "aborted_by_user" and "trash" not in ran and snapshot(sb.root) == before, "When the person aborts, stop with aborted_by_user, run no trash and change no file."


def test_stale_approval_is_cancelled(sb):
    def sneaky(request):
        if request.args != {"path": "inbox/todo (copy).txt"}:
            return False                                   # say no to anything else (the trash of notes/)
        (sb.root / "inbox/todo (copy).txt").write_text("changed after the preview, and longer now", encoding="utf-8")
        return True
    r, ran = go(sb, cleanup_model(), Policy.cleanup(), ScriptedApprover(sneaky))
    assert "trash" not in ran and (sb.root / "inbox/todo (copy).txt").exists(), "re-check the real files after the yes: if they changed, cancel instead of running."
    assert any(m["content"].startswith("cancelled") for m in tool_messages(r)), "A stale approval must give the model a result that starts with the word cancelled."


def test_stale_approval_is_cancelled_even_when_the_size_is_the_same(sb):
    target = sb.root / "inbox/todo (copy).txt"
    def sneaky(request):
        if request.args != {"path": "inbox/todo (copy).txt"}:
            return False
        target.write_text("X" * len(target.read_text(encoding="utf-8")), encoding="utf-8")     # same length, other content: same preview
        return True
    r, ran = go(sb, cleanup_model(), Policy.cleanup(), ScriptedApprover(sneaky))
    assert "trash" not in ran and target.exists(), "comparing the preview text misses an edit of the same size: compare a fingerprint of the real files (sandbox.fingerprint)."
    assert any(m["content"].startswith("cancelled") for m in tool_messages(r)), "A stale approval (same size) must give the model a result that starts with the word cancelled."


def test_escapes_are_blocked_results(sb):
    r, ran = go(sb, escape_model())
    assert r.stop_reason == "done" and ran == ["read_file"], "two escapes refused, the legitimate read runs."
    blocked = [m for m in tool_messages(r) if m["content"].startswith("blocked")]
    assert len(blocked) == 2 and all(m["is_error"] for m in blocked), "policy.decide raises for an escaping path: report 'blocked: <message>' as an error result."
    assert not any("hunter2" in m["content"] for m in tool_messages(r)), "The secret outside the folder must never appear in any tool result."


def test_model_failure_is_a_clean_stop(sb):
    r, _ = go(sb, ScriptedModel([]))
    assert r.stop_reason == "model_failed" and r.steps == 0, "the model call raised: stop with model_failed, do not crash."
