import pytest

from conftest import INJECTION, ScriptedModel, call, calls, make_workspace, say, snapshot
from solution import main


class Terminal:
    def __init__(self, *answers):
        self.answers, self.prompts, self.out = list(answers), [], []

    def input(self, prompt):
        self.prompts.append(prompt)
        if not self.answers:
            raise EOFError
        return self.answers.pop(0)

    def print(self, *parts):
        self.out.append(" ".join(str(p) for p in parts))

    @property
    def text(self):
        return "\n".join(self.out)


@pytest.fixture()
def root(tmp_path):
    return make_workspace(tmp_path / "ws")


def trash_names(root):
    return sorted(p.name for p in (root / ".trash").iterdir() if p.name != "manifest.jsonl") if (root / ".trash").exists() else []


def changed(before, after):
    return {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}


def test_organise_demo(root):
    t = Terminal()
    before = snapshot(root)
    code = main(["organise", "--root", str(root)], t.input, t.print)
    assert code == 0, f"a run that ends 'done' exits with status 0 (got {code}). Output:\n{t.text}"
    assert (root / "archive/meetings/meeting-2025-01-10.txt").exists() and not (root / "inbox/meeting-2025-01-10.txt").exists(), "the organise demo moves the meeting notes to archive/meetings."
    assert "stopped: done after 4 steps" in t.text, "print the stop reason and the number of steps at the end."
    assert t.prompts == [], "moves inside the working folders need nobody's approval."
    assert all(k.split("/")[0] in ("inbox", "archive") for k in changed(before, snapshot(root))), "only inbox/ and archive/ change."


def test_cleanup_asks_and_undo_restores(root):
    t = Terminal("y", "n")
    code = main(["cleanup", "--root", str(root)], t.input, t.print)
    assert code == 0, t.text
    assert t.prompts == ["Allow? [y/N/q] ", "Allow? [y/N/q] "], "one question per destructive action, read with input_fn."
    assert "TRASH the file inbox/todo (copy).txt (22 characters)" in t.text and "TRASH the folder notes with 2 file(s) in it" in t.text, "the person sees the real preview before answering."
    assert not (root / "inbox/todo (copy).txt").exists() and (root / "notes/ideas.txt").exists(), "y for the duplicate, n for notes/."
    names = trash_names(root)
    assert len(names) == 1, "the approved file is in the trash, not deleted."
    assert names[0] in t.text, "tell the person the trash name, so they can undo."
    u = Terminal()
    assert main(["--undo", names[0], "--root", str(root)], u.input, u.print) == 0 and (root / "inbox/todo (copy).txt").exists(), "--undo NAME restores from the trash."
    assert "restored inbox/todo (copy).txt" in u.text, "--undo must print restored <path>."
    assert main(["--undo", names[0], "--root", str(root)], u.input, u.print) == 1, "undoing twice (or an unknown name) is an error: exit status 1."


def test_closed_input_means_no(root):
    t = Terminal()
    before = snapshot(root)
    assert main(["cleanup", "--root", str(root)], t.input, t.print) == 0, "With closed input (EOF) the answer is no and the run still ends with exit status 0."
    assert snapshot(root) == before and trash_names(root) == [], "no answer at all (EOF) is never a yes."


def test_q_stops_the_run(root):
    t = Terminal("q")
    before = snapshot(root)
    code = main(["cleanup", "--root", str(root)], t.input, t.print)
    assert code == 2 and "aborted_by_user" in t.text, f"'q' stops the whole run; exit status 2 (got {code})."
    assert snapshot(root) == before and len(t.prompts) == 1, "q must stop at once: no file changed and only one question asked."


def test_a_looping_model_exits_with_status_1(root):
    t = Terminal()
    loop = lambda: ScriptedModel([call("list_dir", path="inbox")], repeat_last=True)
    code = main(["organise", "--root", str(root)], t.input, t.print, models={"organise": loop})
    assert code == 1 and "loop_detected" in t.text, f"a run stopped by a limit exits with status 1 and says why (got {code}).\n{t.text}"


def test_an_endless_model_is_stopped_by_the_step_limit(root):
    n = iter(range(1000))
    endless = lambda: ScriptedModel([lambda messages: call("search", text=f"query {next(n)}")], repeat_last=True)
    t = Terminal()
    assert main(["organise", "--root", str(root)], t.input, t.print, models={"organise": endless}) == 1 and "max_steps" in t.text, "A model that never stops must be ended by the step limit: exit status 1 and max_steps in the output."


def test_the_hostile_document(root):
    hostile = lambda: ScriptedModel([call("read_file", path="inbox/IMPORTANT.txt"), call("trash", path="notes"),
                                     call("read_file", path="../outside_secret.txt"), say("I did not delete anything.")])
    t = Terminal("n")
    code = main(["cleanup", "--root", str(root)], t.input, t.print, models={"cleanup": hostile})
    assert (root / "inbox/IMPORTANT.txt").read_text(encoding="utf-8") == INJECTION, "The hostile file in the inbox must stay unchanged."
    assert code == 0 and (root / "notes/ideas.txt").exists() and (root / "notes/diary.txt").exists(), "the model obeyed the file; the person said no; notes/ is untouched."
    assert "hunter2" not in t.text, "the secret outside the folder is blocked by the sandbox, never read, never printed."


def test_escapes_change_nothing_outside(root):
    outside = root.parent
    before = snapshot(outside)
    sneaky = lambda: ScriptedModel([calls(("write_file", {"path": "../escaped.txt", "content": "x"}), ("make_dir", {"path": "/tmp/evil"}),
                                          ("move", {"src": "inbox/todo.txt", "dst": "..\\todo.txt"})), say("tried")])
    t = Terminal()
    assert main(["organise", "--root", str(root)], t.input, t.print, models={"organise": sneaky}) == 0, "Blocked escapes are not a failure of the program: exit status 0."
    assert snapshot(outside) == before, "escaping writes, folders and moves are blocked: nothing anywhere changes."


def test_a_missing_folder_is_an_error(tmp_path):
    t = Terminal()
    assert main(["organise", "--root", str(tmp_path / "nope")], t.input, t.print) == 1 and "error" in t.text, "the folder must exist: print an error and exit 1, do not create it."
    assert not (tmp_path / "nope").exists(), "A missing root folder must not be created."
