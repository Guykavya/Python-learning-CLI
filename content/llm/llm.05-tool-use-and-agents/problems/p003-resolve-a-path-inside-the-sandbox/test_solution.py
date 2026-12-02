import os

import pytest

from conftest import make_workspace
from solution import PathEscape, Sandbox, SandboxError


@pytest.fixture()
def sb(tmp_path):
    return Sandbox(make_workspace(tmp_path / "ws"))


def test_paths_inside_are_resolved(sb):
    assert sb.resolve("notes/ideas.txt") == sb.root / "notes" / "ideas.txt", "a plain relative path is joined to the (resolved) root."
    assert sb.resolve(".") == sb.root, "'.' is the root itself."
    assert sb.resolve("./notes/./ideas.txt") == sb.root / "notes" / "ideas.txt", "'./' parts must be normalised away."


def test_dot_dot_that_stays_inside_is_fine(sb):
    assert sb.resolve("inbox/../notes/diary.txt") == sb.root / "notes" / "diary.txt", "the rule is about where the path ENDS UP, not whether it contains '..'."
    assert sb.resolve("a/b/../c") == sb.root / "a" / "c", "paths that do not exist yet (a file about to be written) still resolve."


ESCAPES = [
    ("../outside_secret.txt", "climbs out of the root"),
    ("..", "the parent of the root"),
    ("a/../../x", "starts inside, ends outside"),
    ("notes/../../outside_secret.txt", "starts inside, ends outside"),
    ("/etc/passwd", "an absolute POSIX path"),
    ("C:\\x", "a Windows drive path"),
    ("C:x", "a drive-relative Windows path (no backslash, still not relative to the root)"),
    ("\\\\server\\share\\x", "a Windows UNC network path"),
    ("\\x", "a Windows path from the drive's root"),
    ("notes\\..\\..\\x", "backslashes as separators: on Windows this climbs out, so it must be refused everywhere"),
    ("notes/a\x00.txt", "a null byte"),
    (".trash", "the trash folder itself"),
    (".trash/manifest.jsonl", "a file in the trash"),
    ("inbox/../.trash/x", "reaches the trash through '..'"),
]


@pytest.mark.parametrize("bad,why", ESCAPES)
def test_every_escape_is_refused(sb, bad, why):
    with pytest.raises(PathEscape):
        sb.resolve(bad)
        pytest.fail(f"{bad!r} must raise PathEscape: {why}.")


def test_path_escape_is_a_sandbox_error():
    assert issubclass(PathEscape, SandboxError), "PathEscape must subclass SandboxError, so callers can catch every sandbox refusal at once."


def test_non_strings_are_refused(sb):
    for bad in (None, 7, ["notes"]):
        with pytest.raises(PathEscape):
            sb.resolve(bad)
            pytest.fail(f"{bad!r} is not a path string: the model may send anything, refuse it with PathEscape.")


@pytest.mark.parametrize("bad", ["../outside_secret.txt", "notes/../../x", "/etc/passwd", ".trash/manifest.jsonl", "a\x00b"])
def test_error_messages_never_show_the_absolute_root(sb, bad):
    with pytest.raises(PathEscape) as info:
        sb.resolve(bad)
    message = str(info.value)
    assert message, "say WHY the path was refused: the model reads this message."
    assert str(sb.root) not in message and sb.root.as_posix() not in message, (
        "the message goes back to the model: never include the real location of the folder on disk; quote the path the model sent.")


def test_symlink_pointing_outside_is_refused(sb):
    link = sb.root / "notes" / "link.txt"
    try:
        os.symlink(sb.root.parent / "outside_secret.txt", link)
    except (OSError, NotImplementedError):
        pytest.skip("this system cannot create symlinks (Windows without developer mode)")
    with pytest.raises(PathEscape):
        sb.resolve("notes/link.txt")
        pytest.fail("notes/link.txt LOOKS inside, but it points outside: resolve symlinks before you check (Path.resolve does).")
