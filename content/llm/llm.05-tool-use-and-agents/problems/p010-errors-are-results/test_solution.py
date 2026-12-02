import pytest

from conftest import PathParams, Sandbox, SandboxError, ToolSpec, default_tools, make_workspace
from solution import run_tool

TOOLS = default_tools()
SAFE = (SandboxError,)


@pytest.fixture()
def sb(tmp_path):
    return Sandbox(make_workspace(tmp_path / "ws"))


def assert_clean(result, sb):
    assert set(result) == {"is_error", "content"}, "a result is exactly {'is_error': bool, 'content': str}."
    text = result["content"]
    assert isinstance(text, str), "The content of a result must be a string, also for an error."
    assert "Traceback" not in text and 'File "' not in text, "never put a traceback in a tool result."
    assert str(sb.root) not in text and sb.root.as_posix() not in text, "never show the model the real location of the folder on disk."


def test_success_is_a_result(sb):
    r = run_tool(TOOLS["list_dir"], sb, {"path": "notes"}, SAFE)
    assert r == {"is_error": False, "content": "diary.txt\nideas.txt"}, f"success: is_error False and the tool's text (got {r!r})."


def test_bad_arguments_are_a_result(sb):
    r = run_tool(TOOLS["move"], sb, {"src": "inbox/todo.txt"}, SAFE)
    assert_clean(r, sb)
    assert r["is_error"] is True and r["content"] == "invalid arguments for move: dst: Field required", f"validation errors name the field (got {r['content']!r})."
    r = run_tool(TOOLS["move"], sb, None, SAFE)
    assert r["is_error"] is True and r["content"].startswith("invalid arguments for move: "), "even arguments that are not an object must not raise."


def test_sandbox_errors_are_shown_because_they_are_safe(sb):
    r = run_tool(TOOLS["move"], sb, {"src": "inbox/nothing.txt", "dst": "archive/x.txt"}, SAFE)
    assert r == {"is_error": True, "content": "error: 'inbox/nothing.txt' does not exist"}, f"a SandboxError message is written for the model: show it after 'error: ' (got {r!r})."
    r = run_tool(TOOLS["read_file"], sb, {"path": "../outside_secret.txt"}, SAFE)
    assert_clean(r, sb)
    assert r["is_error"] and "outside the allowed folder" in r["content"] and "hunter2" not in r["content"], "an escape is a refused call, reported as a result."


def crashing(exc):
    def run(sandbox, params):
        raise exc(f"[Errno 2] No such file or directory: '{sandbox.root / params.path}'")
    return ToolSpec("fragile", "A tool with a bug.", PathParams, lambda sb, p: "read", run, lambda sb, p: "", ("path",))


@pytest.mark.parametrize("exc", [FileNotFoundError, ValueError, KeyError, RuntimeError])
def test_unexpected_exceptions_become_a_generic_error(sb, exc):
    r = run_tool(crashing(exc), sb, {"path": "x.txt"}, SAFE)
    assert_clean(r, sb)
    assert r == {"is_error": True, "content": "error: the tool failed unexpectedly"}, (
        f"{exc.__name__} is not a SandboxError: its text may hold internal paths or secrets. Give the model only the generic message.")


def test_safe_errors_are_still_scrubbed(sb):
    def leaky(sandbox, params):
        raise SandboxError(f"cannot open {sandbox.root / params.path}")
    spec = ToolSpec("leaky", "Leaks its folder.", PathParams, lambda sb, p: "read", leaky, lambda sb, p: "", ("path",))
    r = run_tool(spec, sb, {"path": "a.txt"}, SAFE)
    assert_clean(r, sb)
    assert r["is_error"] and r["content"].startswith("error: cannot open <root>"), f"replace the absolute root with '<root>' in shown messages (got {r['content']!r})."


def test_by_default_no_exception_is_trusted(sb):
    r = run_tool(TOOLS["move"], sb, {"src": "inbox/nothing.txt", "dst": "archive/x.txt"})
    assert r == {"is_error": True, "content": "error: the tool failed unexpectedly"}, "with no safe_errors given, every exception gets the generic message (deny by default)."


def test_keyboard_interrupt_is_not_swallowed(sb):
    def stop(sandbox, params):
        raise KeyboardInterrupt
    spec = ToolSpec("stop", "Ctrl+C.", PathParams, lambda sb, p: "read", stop, lambda sb, p: "", ("path",))
    with pytest.raises(KeyboardInterrupt):
        run_tool(spec, sb, {"path": "a"}, SAFE)
        pytest.fail("catch Exception, not BaseException: Ctrl+C must still stop the program.")
