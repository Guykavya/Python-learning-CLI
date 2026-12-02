import pytest

from conftest import make_workspace, snapshot
from solution import PathEscape, Sandbox, SandboxError, default_writer


@pytest.fixture()
def root(tmp_path):
    return make_workspace(tmp_path / "ws")


def test_writes_a_new_file_and_replaces_an_old_one(root):
    sb = Sandbox(root)
    sb.write("notes/new.txt", "café ☕ line one\nline two")
    assert (root / "notes/new.txt").read_text(encoding="utf-8") == "café ☕ line one\nline two", "write the text as UTF-8."
    sb.write("notes/ideas.txt", "replaced")
    assert (root / "notes/ideas.txt").read_text(encoding="utf-8") == "replaced", "Writing to an existing file must replace its old content completely (not append to it)."


def test_no_temporary_file_is_left_after_success(root):
    before = set(snapshot(root))
    Sandbox(root).write("notes/new.txt", "x")
    assert set(snapshot(root)) == before | {"notes/new.txt"}, "after a successful write, only the target file is new: the temporary file was renamed, not copied."


def test_the_writer_gets_a_temporary_file_next_to_the_target(root):
    used = []
    def spy(path, text):
        used.append(path)
        default_writer(path, text)
    sb = Sandbox(root, writer=spy)
    sb.write("notes/ideas.txt", "new text")
    assert len(used) == 1, "call self.writer exactly once per write."
    assert used[0] != sb.root / "notes" / "ideas.txt", "never write into the target itself: a crash mid-way would leave half a file. Write a temporary file, then os.replace."
    assert used[0].parent == sb.root / "notes", "the temporary file must be in the SAME folder as the target, so os.replace is an atomic rename."


def test_too_long_content_is_refused_before_touching_disk(root):
    before = snapshot(root)
    sb = Sandbox(root, max_chars=10)
    with pytest.raises(SandboxError, match="too long"):
        sb.write("notes/ideas.txt", "x" * 11)
    assert snapshot(root) == before, "a refused write changes nothing."
    sb.write("notes/ten.txt", "x" * 10)
    assert (root / "notes/ten.txt").read_text(encoding="utf-8") == "x" * 10, "exactly max_chars characters is allowed."


def test_parent_folder_must_already_exist(root):
    before = snapshot(root)
    with pytest.raises(SandboxError, match="does not exist"):
        Sandbox(root).write("newfolder/deep/a.txt", "x")
    assert snapshot(root) == before and not (root / "newfolder").exists(), "write must not create folders: making a folder is a separate, visible action (make_dir)."


def test_a_folder_cannot_be_overwritten(root):
    with pytest.raises(SandboxError):
        Sandbox(root).write("notes", "x")
        pytest.fail("writing to a folder's path must raise SandboxError.")
    assert (root / "notes/ideas.txt").exists(), "A refused write to a folder path must leave the files inside that folder untouched."


@pytest.mark.parametrize("bad", ["../outside.txt", "/tmp/x.txt", "C:\\x.txt", "notes/../../x.txt", ".trash/x.txt"])
def test_escapes_are_refused(root, bad):
    before = snapshot(root.parent)
    with pytest.raises(PathEscape):
        Sandbox(root).write(bad, "pwned")
        pytest.fail(f"{bad!r}: every path goes through self.resolve first.")
    assert snapshot(root.parent) == before, "nothing may be written anywhere."


def half_then_fail(path, text):
    """A writer that dies half way, like a full disk or a power cut."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(text[: len(text) // 2])
    raise OSError("disk full (simulated)")


def test_failure_mid_way_keeps_the_old_file_and_leaves_no_debris(root):
    before = snapshot(root)
    sb = Sandbox(root, writer=half_then_fail)
    with pytest.raises(OSError, match="disk full"):
        sb.write("notes/ideas.txt", "a completely new text for the ideas file")
    assert (root / "notes/ideas.txt").read_text(encoding="utf-8") == "idea: a folder-tidying agent", "the old file must be untouched when the write fails (write to a temporary file first)."
    assert snapshot(root) == before, "delete the half-written temporary file when the writer fails, then re-raise."


def test_failure_on_a_new_file_creates_nothing(root):
    before = snapshot(root)
    with pytest.raises(OSError):
        Sandbox(root, writer=half_then_fail).write("notes/brand-new.txt", "some text")
    assert snapshot(root) == before, "a failed write of a new file leaves no file at all, not even an empty or half one."
