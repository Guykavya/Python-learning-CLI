import pytest
from pydantic import BaseModel, Field

from conftest import ToolSpec, default_tools
from solution import validate_args

TOOLS = default_tools()


def check_message(msg, tool):
    assert isinstance(msg, str) and msg.startswith(f"invalid arguments for {tool}: "), f"start the message with 'invalid arguments for {tool}: ' so the model knows which call failed (got {msg!r})."
    assert "Traceback" not in msg and "pydantic" not in msg.lower() and "http" not in msg, (
        "no traceback, no library names, no documentation links: str(ValidationError) contains them; build the message from exc.errors().")
    assert "\n" not in msg and len(msg) < 300, "keep the message short, on one line: it is shown to the model on every later step."


def test_valid_arguments_come_back_parsed():
    params, error = validate_args(TOOLS["move"], {"src": "inbox/todo.txt", "dst": "archive/todo.txt"})
    assert error is None, f"valid arguments must give no error (got {error!r})."
    assert params.src == "inbox/todo.txt" and params.dst == "archive/todo.txt", "return the parsed Pydantic object, so the tool reads params.src."


def test_missing_field_is_named():
    params, msg = validate_args(TOOLS["move"], {"src": "inbox/todo.txt"})
    assert params is None, "on failure the first item is None."
    check_message(msg, "move")
    assert "dst" in msg and "required" in msg.lower(), "name the missing field ('dst: Field required'): the model can act on that."


def test_wrong_type_is_named():
    params, msg = validate_args(TOOLS["move"], {"src": 7, "dst": "b"})
    check_message(msg, "move")
    assert "src" in msg and "string" in msg, "name the field and what was expected."
    assert "dst" not in msg, "only report the fields that are wrong."


def test_extra_fields_are_rejected():
    params, msg = validate_args(TOOLS["move"], {"src": "a", "dst": "b", "force": True})
    assert params is None, "an unknown argument (force) must be rejected, not silently ignored: the model believes it did something."
    check_message(msg, "move")
    assert "force" in msg and "src" in msg and "dst" in msg, "name the unknown argument and list the allowed ones, so the model can repair the call."


def test_all_problems_are_reported_at_once():
    params, msg = validate_args(TOOLS["move"], {"src": "a", "overwrite": True})
    check_message(msg, "move")
    assert "overwrite" in msg and "dst" in msg, "report the unknown argument AND the missing one in one message: one repair round instead of two."


def test_constraints_from_the_model_are_enforced():
    params, msg = validate_args(TOOLS["search"], {"text": ""})
    check_message(msg, "search")
    assert "text" in msg, "min_length=1 on 'text' must be reported with the field name."


def test_arguments_that_are_not_an_object():
    for bad in (None, ["inbox"], "inbox"):
        params, msg = validate_args(TOOLS["list_dir"], bad)
        assert params is None, f"{bad!r} is not an object of named arguments."
        check_message(msg, "list_dir")


def test_works_for_any_tool_spec():
    class Rename(BaseModel):
        path: str
        new_name: str = Field(max_length=10)

    spec = ToolSpec("rename", "Rename a file.", Rename, lambda sb, p: "write", lambda sb, p: "", lambda sb, p: "", ("path",))
    params, msg = validate_args(spec, {"path": "a.txt", "new_name": "a-very-long-name.txt"})
    check_message(msg, "rename")
    assert "new_name" in msg, "use spec.params (the tool's own Pydantic model), not a fixed list of fields."
    assert validate_args(spec, {"path": "a.txt", "new_name": "b.txt"})[1] is None, "Valid arguments must give no error message (None): only reject what the tool own model rejects."
