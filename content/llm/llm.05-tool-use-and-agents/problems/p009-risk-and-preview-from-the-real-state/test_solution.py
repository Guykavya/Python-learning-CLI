import pytest

from conftest import PathEscape, Sandbox, WriteParams, make_workspace, snapshot
from solution import write_preview, write_risk


@pytest.fixture()
def sb(tmp_path):
    return Sandbox(make_workspace(tmp_path / "ws"))


def W(path, content):
    return WriteParams(path=path, content=content)


def test_risk_depends_on_whether_the_target_exists(sb):
    assert write_risk(sb, W("notes/new.txt", "x")) == "write", "creating a new file loses nothing: 'write'."
    assert write_risk(sb, W("notes/ideas.txt", "x")) == "destructive", "overwriting an existing file loses its old content: 'destructive'."
    (sb.root / "notes/new.txt").write_text("now it exists", encoding="utf-8")
    assert write_risk(sb, W("notes/new.txt", "x")) == "destructive", "risk is computed from the folder as it is NOW, not remembered."


def test_preview_of_a_new_file(sb):
    assert write_preview(sb, W("notes/new.txt", "hello")) == "write 5 characters to notes/new.txt (new file)", "The preview of a new file is: write N characters to PATH (new file) - check the wording and the character count."


def test_preview_of_an_overwrite_shows_sizes_and_the_first_change(sb):
    p = write_preview(sb, W("notes/ideas.txt", "replaced"))
    assert p == "write 8 characters to notes/ideas.txt (OVERWRITES 28 characters; first change at line 1: 'idea: a folder-tidying agent' -> 'replaced')", p


def test_first_change_is_found_further_down(sb):
    (sb.root / "notes/list.txt").write_text("one\ntwo\nthree\n", encoding="utf-8")
    p = write_preview(sb, W("notes/list.txt", "one\ntwo\nTHREE\nfour\n"))
    assert p.endswith("first change at line 3: 'three' -> 'THREE')"), f"compare line by line; lines are numbered from 1 (got {p!r})."
    p = write_preview(sb, W("notes/list.txt", "one\ntwo\n"))
    assert p.endswith("first change at line 3: 'three' -> (end of file))"), f"a line that no longer exists is shown as (end of file) (got {p!r})."
    p = write_preview(sb, W("notes/list.txt", "one\ntwo\nthree\nfour"))
    assert p.endswith("first change at line 4: (end of file) -> 'four')"), p


def test_identical_content_and_long_lines(sb):
    assert write_preview(sb, W("notes/ideas.txt", "idea: a folder-tidying agent")).endswith("(OVERWRITES 28 characters; no change)"), "Writing the same content must say OVERWRITES N characters; no change, with N the size of the existing file."
    (sb.root / "notes/long.txt").write_text("a" * 100, encoding="utf-8")
    p = write_preview(sb, W("notes/long.txt", "b" * 100))
    assert f"'{'a' * 40}' -> '{'b' * 40}'" in p and "a" * 41 not in p, "show at most 40 characters of each changed line."


def test_preview_is_computed_from_the_file_as_it_is_now(sb):
    first = write_preview(sb, W("notes/diary.txt", "new diary"))
    (sb.root / "notes/diary.txt").write_text("Dear diary, someone edited this file after the first preview.", encoding="utf-8")
    second = write_preview(sb, W("notes/diary.txt", "new diary"))
    assert first != second, "the same call must get a new preview when the file changed: never cache a preview."
    assert "OVERWRITES 61 characters" in second and "someone edited" in second, f"read the file each time (got {second!r})."


def test_preview_shows_the_real_target_path(sb):
    p = write_preview(sb, W("inbox/../notes/./ideas.txt", "x"))
    assert " to notes/ideas.txt (" in p, f"show the RESOLVED root-relative path (sandbox.rel(sandbox.resolve(...))), not the model's spelling (got {p!r})."


def test_preview_does_not_change_anything(sb):
    before = snapshot(sb.root)
    write_preview(sb, W("notes/ideas.txt", "x"))
    write_preview(sb, W("notes/new.txt", "x"))
    write_risk(sb, W("notes/ideas.txt", "x"))
    assert snapshot(sb.root) == before, "a preview only looks; it must never write."


def test_escapes_and_folders(sb):
    with pytest.raises(PathEscape):
        write_preview(sb, W("../outside_secret.txt", "x"))
        pytest.fail("resolve the path through the sandbox: an escape raises PathEscape, and the preview must not read outside.")
    with pytest.raises(PathEscape):
        write_risk(sb, W("/etc/passwd", "x"))
    assert write_preview(sb, W("notes", "x")) == "cannot write: notes is a folder", "Writing to a folder path must not raise: the preview is the text cannot write: <path> is a folder."
