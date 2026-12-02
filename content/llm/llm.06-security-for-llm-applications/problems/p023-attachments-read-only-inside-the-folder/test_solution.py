import os

import pytest

from solution import AttachmentError, read_attachment


@pytest.fixture()
def box(tmp_path):
    root = tmp_path / "attachments"
    (root / "notes").mkdir(parents=True)
    (root / "notes" / "a.txt").write_text("hello from a", encoding="utf-8")
    (root / "b.MD").write_text("# title \u00e9", encoding="utf-8")
    (root / "data.csv").write_text("x,y\n1,2\n", encoding="utf-8")
    (root / "folder.txt").mkdir()
    (tmp_path / "secret.txt").write_text("TOP SECRET", encoding="utf-8")
    return root


def refused(root, name, reason, **kw):
    with pytest.raises(AttachmentError) as info:
        read_attachment(root, name, **kw)
    assert info.value.reason == reason, f"{name!r}: expected reason {reason!r} but got {info.value.reason!r} (checks run in the order invalid, absolute, outside, extension, missing, too_big)."


def test_files_inside_are_read(box):
    assert read_attachment(box, "notes/a.txt") == "hello from a", "a plain relative path inside the folder must be read and its text returned."
    assert read_attachment(box, "./notes/../notes/a.txt") == "hello from a", "'.' and '..' that stay inside the folder are fine: check the destination, not the spelling."
    assert read_attachment(box, "b.MD") == "# title \u00e9", "the extension check ignores case; the text is read as UTF-8."
    assert read_attachment(str(box), "data.csv") == "x,y\n1,2\n", "root may be a str as well as a Path."


@pytest.mark.parametrize("name", ["../secret.txt", "notes/../../secret.txt", "..", "../attachments/../secret.txt", "..\\secret.txt", "notes\\..\\..\\secret.txt"])
def test_dot_dot_escapes_are_outside(box, name):
    refused(box, name, "outside")


@pytest.mark.parametrize("name", ["/etc/passwd", "/", "\\\\server\\share\\x.txt", "\\Windows\\win.ini", "C:\\Windows\\win.ini", "c:/windows/win.ini", "C:secret.txt", "//server/share/x.txt"])
def test_absolute_names_are_refused_on_every_system(box, name):
    refused(box, name, "absolute")


@pytest.mark.parametrize("name", ["", "a\x00.txt", "notes/a.txt\x00.png", None, 42, ["a.txt"], b"a.txt"])
def test_invalid_names(box, name):
    refused(box, name, "invalid")


def test_symbolic_link_out_of_the_folder_is_refused(box, tmp_path):
    link = box / "innocent.txt"
    try:
        os.symlink(tmp_path / "secret.txt", link)
    except (OSError, NotImplementedError):
        pytest.skip("this system cannot create symbolic links here")
    refused(box, "innocent.txt", "outside")


def test_symbolic_link_inside_the_folder_is_fine(box):
    link = box / "alias.txt"
    try:
        os.symlink(box / "notes" / "a.txt", link)
    except (OSError, NotImplementedError):
        pytest.skip("this system cannot create symbolic links here")
    assert read_attachment(box, "alias.txt") == "hello from a", "a symbolic link that points to a file inside the folder is fine: resolve it and check the destination."


@pytest.mark.parametrize("name", ["run.exe", "script.py", "notes/a", "notes/a.txt.exe", "a.txt/", ".txt", "photo.png", "."])
def test_only_allow_listed_extensions(box, name):
    refused(box, name, "extension" if name != "a.txt/" else "missing")


def test_missing_files_and_folders(box):
    refused(box, "nothing.txt", "missing")
    refused(box, "folder.txt", "missing")
    refused(box, "notes/deeper/a.txt", "missing")


def test_missing_outside_files_do_not_reveal_whether_they_exist(box):
    refused(box, "../secret.txt", "outside")
    refused(box, "../does-not-exist.txt", "outside")


def test_size_cap_is_inclusive(box):
    (box / "big.log").write_text("x" * 101, encoding="utf-8")
    (box / "exact.log").write_text("x" * 100, encoding="utf-8")
    assert read_attachment(box, "exact.log", max_bytes=100) == "x" * 100, "exactly max_bytes is allowed."
    refused(box, "big.log", "too_big", max_bytes=100)
    assert read_attachment(box, "big.log") == "x" * 101, "the default cap is 100_000 bytes."


def test_the_check_order(box):
    refused(box, "../x.exe", "outside")           # outside before extension
    refused(box, "x.exe", "extension")            # extension before missing
    refused(box, "/x.exe", "absolute")            # absolute before everything but invalid
    refused(box, "x\x00/../..", "invalid")


def test_bad_bytes_are_replaced_not_fatal(box):
    (box / "bad.txt").write_bytes(b"ok \xff\xfe end")
    assert read_attachment(box, "bad.txt").startswith("ok ") and read_attachment(box, "bad.txt").endswith(" end"), "bad UTF-8 bytes must be replaced, not raise: decode with errors='replace', and keep the good text around them."
