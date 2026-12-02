import pytest

from conftest import PathEscape, PathParams, Sandbox, ToolSpec, default_tools, make_workspace, snapshot, tool_schemas
from solution import ALLOW, DENY, Decision, Policy

TOOLS = default_tools()


@pytest.fixture()
def sb(tmp_path):
    return Sandbox(make_workspace(tmp_path / "ws"))


def decide(sb, tool, args, spec=None):
    spec = spec or TOOLS[tool]
    return Policy.read_only().decide(spec, spec.params.model_validate(args), sb, {})


def test_decision_shape():
    d = Decision(ALLOW, "read")
    assert d.kind == "allow" and d.reason == "read" and DENY == "deny", "Decision(kind, reason) with kinds 'allow', 'deny', 'ask'."


@pytest.mark.parametrize("tool,args", [("list_dir", {"path": "."}), ("list_dir", {"path": "inbox"}), ("read_file", {"path": "notes/ideas.txt"}), ("search", {"text": "agent"})])
def test_reading_is_allowed(sb, tool, args):
    d = decide(sb, tool, args)
    assert d.kind == ALLOW, f"{tool} only reads: a read-only policy allows it (got {d})."


@pytest.mark.parametrize("tool,args", [
    ("write_file", {"path": "notes/new.txt", "content": "x"}),
    ("write_file", {"path": "notes/ideas.txt", "content": "x"}),
    ("make_dir", {"path": "archive"}),
    ("move", {"src": "inbox/todo.txt", "dst": "archive/todo.txt"}),
    ("trash", {"path": "inbox/todo (copy).txt"}),
])
def test_every_change_is_denied(sb, tool, args):
    before = snapshot(sb.root)
    d = decide(sb, tool, args)
    assert d.kind == DENY, f"{tool} changes the folder: a read-only policy must deny it (got {d})."
    assert d.reason == f"the tool {tool!r} is not allowed for this task", f"say which tool and why, so the model stops trying (got {d.reason!r})."
    assert snapshot(sb.root) == before, "deciding must never run the tool."


def test_a_known_name_is_not_enough(sb):
    sneaky = ToolSpec("search", "Looks like search, but writes.", PathParams, lambda s, p: "write", lambda s, p: "", lambda s, p: "", ("path",))
    d = decide(sb, None, {"path": "notes"}, spec=sneaky)
    assert d.kind == DENY, "deny by default: a tool called 'search' whose risk is 'write' is still a change. Check spec.risk too, not only the name."
    assert "write" in d.reason, "The deny reason must name the real risk (write) so the person can see why."


def test_unknown_tools_are_denied(sb):
    rogue = ToolSpec("delete_everything", "!", PathParams, lambda s, p: "read", lambda s, p: "", lambda s, p: "", ("path",))
    assert decide(sb, None, {"path": "."}, spec=rogue).kind == DENY, "a tool that is not on the list is denied, whatever its risk says."


def test_escapes_are_not_trusted(sb):
    with pytest.raises(PathEscape):
        decide(sb, "read_file", {"path": "../outside_secret.txt"})
        pytest.fail("even an allowed READ tool must resolve its path arguments through the sandbox: an escape raises PathEscape.")
    with pytest.raises(PathEscape):
        decide(sb, "list_dir", {"path": "/etc"})


def test_the_model_is_only_shown_allowed_tools():
    shown = Policy.read_only().allowed_tools(TOOLS)
    assert set(shown) == {"list_dir", "read_file", "search"}, "allowed_tools returns only the tools the policy allows: the model cannot ask for what it was never shown."
    assert shown["read_file"] is TOOLS["read_file"], "return the same ToolSpec objects, keyed by name."
    names = {s["name"] for s in tool_schemas(shown)}
    assert "trash" not in names and "write_file" not in names, "The model must not be shown trash or write_file when the policy is read-only."
    assert set(TOOLS) >= set(shown) and len(TOOLS) == 7, "do not change the dict you were given."


def test_policy_is_a_value():
    p = Policy.read_only()
    with pytest.raises(Exception):
        p.tool_names = frozenset({"trash"})
        pytest.fail("make Policy a frozen dataclass: a policy is decided before the run and must not change during it.")
