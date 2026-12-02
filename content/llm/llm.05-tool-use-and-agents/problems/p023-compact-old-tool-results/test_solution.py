import copy

from solution import compact


def transcript(n_reads=6, size=900):
    msgs = [{"role": "user", "content": "task " + "t" * 400}]
    for i in range(n_reads):
        msgs.append({"role": "assistant", "text": "", "tool_calls": [{"id": f"c{i}", "name": "read_file", "args": {"path": f"f{i}.txt"}}]})
        msgs.append({"role": "tool", "tool_call_id": f"c{i}", "name": "read_file", "content": str(i) * size, "is_error": False})
    msgs.append({"role": "assistant", "text": "done", "tool_calls": []})
    return msgs


def test_old_tool_results_are_shortened_with_a_marker():
    msgs = transcript()
    shown = compact(msgs, keep=4, max_old_chars=200)
    assert shown[2]["content"] == "0" * 200 + "... [older result shortened from 900 characters]", f"keep the first max_old_chars characters and say how long the original was (got {shown[2]['content'][-60:]!r})."


def test_recent_messages_are_untouched():
    msgs = transcript()
    shown = compact(msgs, keep=4)
    assert shown[-4:] == msgs[-4:], "the last `keep` messages are shown in full: the model needs its recent results."
    assert shown[-2]["content"] == "5" * 900 and shown[-4]["content"] == "4" * 900, "The two messages before the last two are kept in full too: keep means the last N messages are untouched."


def test_only_tool_results_change_and_nothing_else():
    msgs = transcript()
    shown = compact(msgs, keep=2)
    assert len(shown) == len(msgs), "never drop messages: every call must keep its result."
    assert [m["role"] for m in shown] == [m["role"] for m in msgs], "roles and order stay the same."
    for a, b in zip(msgs, shown):
        if a["role"] != "tool":
            assert a == b, "user and assistant messages are never changed."
        else:
            assert {k: v for k, v in a.items() if k != "content"} == {k: v for k, v in b.items() if k != "content"}, "keep tool_call_id, name and is_error: only the content is shortened."
    assert shown[0]["content"] == msgs[0]["content"], "the first message (the task) is never shortened, even if it is long and old."


def test_short_results_and_exact_limit_are_kept():
    msgs = transcript(size=200)
    assert compact(msgs, keep=1) == msgs, "results of max_old_chars characters or fewer are already short: leave them as they are."
    msgs = transcript(size=201)
    assert compact(msgs, keep=1)[2]["content"].startswith("0" * 200 + "... [older result shortened from 201 characters]"), "A result of 201 characters is old and too long: keep the first 200 characters, then the note ... [older result shortened from 201 characters]."


def test_the_input_is_not_mutated():
    msgs = transcript()
    original = copy.deepcopy(msgs)
    compact(msgs, keep=2)
    assert msgs == original, "compact builds a NEW list of new dicts for the model; the stored transcript (and the checkpoint) keeps the full results."


def test_keep_bigger_than_the_transcript_and_keep_zero():
    msgs = transcript(n_reads=2)
    assert compact(msgs, keep=100) == msgs, "keep >= len(messages): nothing is old."
    shown = compact(msgs, keep=0)
    assert all(len(m["content"]) < 300 for m in shown if m["role"] == "tool"), "keep=0: every tool result is old."
    assert compact([], keep=3) == [], "An empty transcript gives an empty list."


def test_errors_are_shortened_too():
    msgs = transcript(n_reads=3)
    msgs[2] = {**msgs[2], "is_error": True, "content": "error: " + "x" * 500}
    shown = compact(msgs, keep=2)
    assert "shortened from 507 characters" in shown[2]["content"] and shown[2]["is_error"] is True, "An old error result is shortened too and must still be marked is_error True; the note counts the whole 507 characters."
