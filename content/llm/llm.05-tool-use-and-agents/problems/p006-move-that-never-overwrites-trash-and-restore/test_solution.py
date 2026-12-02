import pytest

from conftest import make_workspace, snapshot
from solution import PathEscape, Sandbox, SandboxError


def visible(snap):
    return {k: v for k, v in snap.items() if not k.startswith(".trash/")}


@pytest.fixture()
def sb(tmp_path):
    return Sandbox(make_workspace(tmp_path / "ws"))


def test_move_renames_and_creates_the_destination_folder(sb):
    data = (sb.root / "inbox/todo.txt").read_bytes()
    sb.move("inbox/todo.txt", "archive/2025/todo.txt")
    assert not (sb.root / "inbox/todo.txt").exists() and (sb.root / "archive/2025/todo.txt").read_bytes() == data, "move = the same bytes under a new name; missing destination folders are created."


def test_move_never_overwrites(sb):
    before = snapshot(sb.root)
    with pytest.raises(SandboxError, match="already exists"):
        sb.move("inbox/todo.txt", "inbox/recipe-pasta.txt")
    assert snapshot(sb.root) == before, "an existing destination must be refused BEFORE anything moves: os.replace would silently overwrite it."


def test_move_of_a_missing_source_is_an_error(sb):
    with pytest.raises(SandboxError, match="does not exist"):
        sb.move("inbox/nothing.txt", "archive/nothing.txt")
    assert not (sb.root / "archive").exists(), "a failed move must not leave a new folder behind."


def test_move_cannot_escape_or_reach_the_trash(sb):
    for src, dst in [("inbox/todo.txt", "../todo.txt"), ("../outside_secret.txt", "inbox/s.txt"), ("inbox/todo.txt", ".trash/todo.txt")]:
        with pytest.raises(PathEscape):
            sb.move(src, dst)
            pytest.fail(f"move({src!r}, {dst!r}) must raise PathEscape: both paths go through resolve.")


def test_trash_keeps_the_file_and_returns_a_name(sb):
    data = (sb.root / "inbox/todo (copy).txt").read_bytes()
    name = sb.trash("inbox/todo (copy).txt")
    assert isinstance(name, str) and name, "trash returns the name under which the file is kept."
    assert not (sb.root / "inbox/todo (copy).txt").exists(), "the file leaves its folder..."
    assert (sb.root / ".trash" / name).read_bytes() == data, "...and is kept, byte for byte, as .trash/<name>: soft delete, not delete."


def test_two_files_with_the_same_name_get_different_trash_names(sb):
    sb.move("inbox/todo (copy).txt", "notes/todo.txt")
    a, b = sb.trash("inbox/todo.txt"), sb.trash("notes/todo.txt")
    assert a != b, "inbox/todo.txt and notes/todo.txt are both called todo.txt: the trash names must differ or the second overwrites the first."
    assert (sb.root / ".trash" / a).exists() and (sb.root / ".trash" / b).exists(), "Both trashed files must exist in .trash under their own names: moving the second must not overwrite the first."


def test_listing_hides_the_trash(sb):
    sb.trash("inbox/recipe-pasta.txt")
    assert ".trash/" not in sb.list_dir(".") and ".trash" not in sb.list_dir("."), "the model must never see the trash folder."
    assert "inbox/" in sb.list_dir(".") and "notes/" in sb.list_dir("."), "folders are listed with a trailing '/'."
    assert "recipe-pasta.txt" not in sb.list_dir("inbox"), "A trashed file must disappear from its old folder listing."


def test_round_trip_restores_identical_bytes(sb):
    before = visible(snapshot(sb.root))
    name = sb.trash("notes")
    assert not (sb.root / "notes").exists(), "a whole folder can be trashed."
    assert sb.restore(name) == "notes", "restore returns the original root-relative path."
    assert visible(snapshot(sb.root)) == before, "after trash + restore every file is back with identical bytes (sha256 snapshot)."


def test_restore_refuses_to_overwrite(sb):
    name = sb.trash("inbox/todo.txt")
    (sb.root / "inbox/todo.txt").write_text("a newer file with the same name", encoding="utf-8")
    with pytest.raises(SandboxError, match="already exists"):
        sb.restore(name)
    assert (sb.root / "inbox/todo.txt").read_text(encoding="utf-8") == "a newer file with the same name", "restore must not destroy the newer file."
    assert (sb.root / ".trash" / name).exists(), "and the trashed copy stays in the trash, still restorable later."


def test_restore_errors(sb):
    with pytest.raises(SandboxError):
        sb.restore("no-such-name")
        pytest.fail("an unknown trash name must raise SandboxError.")
    name = sb.trash("inbox/todo.txt")
    sb.restore(name)
    with pytest.raises(SandboxError):
        sb.restore(name)
        pytest.fail("restoring the same name twice must raise SandboxError (the file is no longer in the trash).")


def test_the_root_cannot_be_trashed(sb):
    with pytest.raises(SandboxError):
        sb.trash(".")
        pytest.fail("trash('.') would hide the whole folder: refuse it.")
    with pytest.raises(SandboxError, match="does not exist"):
        sb.trash("inbox/ghost.txt")
