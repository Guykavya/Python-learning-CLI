import json
from collections import Counter

import pytest

from conftest import ScriptedModel, call, calls, say
from solution import RunState, resume, run


class Crash(BaseException):
    """A simulated power cut: not an Exception, so nothing catches it by accident."""


def make_tools(path, crash_on=None):
    """'append' adds a line to a file: running it twice is visible. ran counts executions per line."""
    ran = Counter()
    armed = {"on": crash_on is not None}
    def append(line):
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        ran[line] += 1
        if armed["on"] and line == crash_on:
            armed["on"] = False
            raise Crash("power cut right after the tool did its work")
        return f"appended {line}"
    return {"append": append}, ran, armed


def lines(path):
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def test_round_trip(tmp_path):
    s = RunState("tidy", [{"role": "user", "content": "tidy"}], steps=2, started=["call_1"], done=["call_1"], stop_reason=None, final_text="")
    text = s.to_json()
    assert isinstance(json.loads(text), dict), "to_json returns a JSON object as text."
    assert RunState.from_json(text) == s, "from_json(to_json(state)) must give an equal state: every field, including the journal."


def test_a_normal_run_finishes_and_saves(tmp_path):
    out, cp = tmp_path / "out.txt", tmp_path / "run.json"
    tools, ran, _ = make_tools(out)
    state = run(ScriptedModel([call("append", line="a"), say("done")]), tools, "write a", cp)
    assert state.stop_reason == "done" and state.final_text == "done" and lines(out) == ["a"], "A normal run must finish with done, the final text, and the one line written."
    saved = RunState.from_json(cp.read_text(encoding="utf-8"))
    assert saved.stop_reason == "done" and saved.steps == 2, "the final state is saved too."
    assert not list(tmp_path.glob("*.tmp")), "save atomically: write a temporary file, then os.replace; leave no .tmp behind."


def test_crash_in_the_model_resumes_without_repeating(tmp_path):
    out, cp = tmp_path / "out.txt", tmp_path / "run.json"
    tools, ran, _ = make_tools(out)
    def boom(messages):
        raise Crash("power cut during the 3rd model call")
    with pytest.raises(Crash):
        run(ScriptedModel([call("append", line="a"), call("append", line="b"), boom]), tools, "t", cp)
    saved = RunState.from_json(cp.read_text(encoding="utf-8"))
    assert saved.steps == 2 and lines(out) == ["a", "b"], "the checkpoint holds the two finished steps."
    state = resume(cp, ScriptedModel([say("finished after the restart")]), tools)
    assert state.stop_reason == "done" and state.final_text == "finished after the restart" and state.steps == 3, "After the resume the run must be done, with the final text of the new model and 3 steps in total."
    assert ran == {"a": 1, "b": 1} and lines(out) == ["a", "b"], "resume continues from the checkpoint: finished tool calls are NOT run again."


def test_crash_inside_a_tool_call_is_not_retried(tmp_path):
    out, cp = tmp_path / "out.txt", tmp_path / "run.json"
    tools, ran, _ = make_tools(out, crash_on="b")
    model = ScriptedModel([calls(("append", {"line": "a"}), ("append", {"line": "b"}), ("append", {"line": "c"})), say("x")])
    with pytest.raises(Crash):
        run(model, tools, "t", cp)
    assert lines(out) == ["a", "b"], "the crash came after 'b' was written but before it was marked done."
    state = resume(cp, ScriptedModel([say("all three handled")]), tools)
    assert ran == {"a": 1, "b": 1, "c": 1}, (f"each call must run at most once (got {dict(ran)}). Journal the call id as STARTED before running it, "
                                             "and mark it DONE after; on resume, a started-but-not-done call is reported, not run again.")
    assert lines(out) == ["a", "b", "c"], "After the resume the call c, which never started, must run: the output file must have a, b and c."
    results = {m["tool_call_id"]: m for m in state.messages if m["role"] == "tool"}
    ids = [c["id"] for c in state.messages[1]["tool_calls"]]
    assert list(results) == ids, "every call id gets exactly one tool result, in order."
    assert results[ids[1]]["is_error"] and "interrupted" in results[ids[1]]["content"], "tell the model the call was interrupted and may have run: it should check, not blindly retry."
    assert not results[ids[0]]["is_error"] and not results[ids[2]]["is_error"], "Only the interrupted call b is an error: the other two results must have is_error False."
    assert state.stop_reason == "done" and state.final_text == "all three handled", "After the resume the run must end done with the final text of the new model."


def test_the_checkpoint_is_valid_json_after_a_crash(tmp_path):
    out, cp = tmp_path / "out.txt", tmp_path / "run.json"
    tools, _, _ = make_tools(out, crash_on="a")
    with pytest.raises(Crash):
        run(ScriptedModel([call("append", line="a"), say("x")]), tools, "t", cp)
    saved = RunState.from_json(cp.read_text(encoding="utf-8"))
    assert len(saved.started) == 1 and saved.done == [], "the journal says: one call started, none done. It was saved BEFORE the tool ran."


def test_resuming_a_finished_run_does_nothing(tmp_path):
    out, cp = tmp_path / "out.txt", tmp_path / "run.json"
    tools, ran, _ = make_tools(out)
    run(ScriptedModel([say("nothing to do")]), tools, "t", cp)
    state = resume(cp, ScriptedModel([]), tools)
    assert state.stop_reason == "done" and state.final_text == "nothing to do", "a finished run is returned as it is: do not call the model again (this one has no steps and would raise)."


def test_step_limit(tmp_path):
    tools, _, _ = make_tools(tmp_path / "out.txt")
    state = run(ScriptedModel([call("append", line="x")], repeat_last=True), tools, "t", tmp_path / "run.json", max_steps=3)
    assert state.stop_reason == "max_steps" and state.steps == 3, "With an endless model the run must stop with max_steps after exactly max_steps (3) steps."
