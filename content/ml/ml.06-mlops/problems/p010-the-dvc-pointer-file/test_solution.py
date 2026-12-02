import hashlib
import os
import pathlib
import subprocess
import sys

import pytest
import yaml

from solution import read_pointer, write_pointer


def test_the_pointer_has_the_exact_format(tmp_path):
    f = tmp_path / "customers.csv"
    f.write_bytes(b"a,b\n1,2\n")
    p = write_pointer(f)
    assert p == tmp_path / "customers.csv.dvc", "The pointer file is the data file's path plus '.dvc', next to it."
    md5 = hashlib.md5(b"a,b\n1,2\n").hexdigest()
    assert p.read_bytes() == f"outs:\n- md5: {md5}\n  size: 8\n  hash: md5\n  path: customers.csv\n".encode(), \
        "Five lines: 'outs:', '- md5: ...', '  size: ...', '  hash: md5', '  path: <file name>', each ending in \\n (note the two spaces before size, hash and path)."


def test_md5_is_the_plain_md5_of_the_bytes_also_with_crlf(tmp_path):
    f = tmp_path / "windows.csv"
    f.write_bytes(b"a,b\r\n1,2\r\n")
    got = read_pointer(write_pointer(f))
    assert got["md5"] == hashlib.md5(b"a,b\r\n1,2\r\n").hexdigest(), "Hash the raw bytes (read_bytes), without converting line endings."
    assert got["size"] == 10, "size is the number of bytes of the file."


def test_path_is_the_file_name_without_folders(tmp_path):
    (tmp_path / "data").mkdir()
    f = tmp_path / "data" / "x.csv"
    f.write_bytes(b"x")
    assert read_pointer(write_pointer(f))["path"] == "x.csv", "path is only the file name, because the pointer sits next to the data."
    assert read_pointer(write_pointer(str(f)))["path"] == "x.csv", "A str path must work too."


def test_read_pointer_returns_an_int_size_and_only_three_keys(tmp_path):
    p = tmp_path / "hand.dvc"
    p.write_text("outs:\n- md5: 0123456789abcdef0123456789abcdef\n  size: 129238\n  hash: md5\n  path: customers.csv\n", encoding="utf-8")
    assert read_pointer(p) == {"md5": "0123456789abcdef0123456789abcdef", "size": 129238, "path": "customers.csv"}, \
        "Read the first entry under 'outs' and return exactly md5, size (an int) and path."


def test_the_pointer_changes_when_one_byte_changes(tmp_path):
    f = tmp_path / "x.csv"
    f.write_bytes(b"1,2,3\n")
    first = read_pointer(write_pointer(f))
    f.write_bytes(b"1,2,4\n")
    second = read_pointer(write_pointer(f))
    assert first["md5"] != second["md5"] and first["size"] == second["size"], "Same size, one byte different: only the md5 changes. That is the whole point of a content hash."


def dvc_exe():
    exe = pathlib.Path(sys.executable).with_name("dvc.exe" if os.name == "nt" else "dvc")
    return exe if exe.exists() else None


def test_agrees_with_the_real_dvc(tmp_path):
    exe = dvc_exe()
    if exe is None:
        pytest.skip("the dvc program is not installed next to this Python")
    env = {**os.environ, "DVC_NO_ANALYTICS": "1", "NO_COLOR": "1"}
    real = tmp_path / "real"
    real.mkdir()
    payload = b"customer_id,spend\r\n1,10.5\r\n2,20.25\r\n"
    (real / "data.csv").write_bytes(payload)
    for args in (["init", "--no-scm"], ["add", "data.csv"]):
        r = subprocess.run([str(exe), *args], cwd=real, env=env, capture_output=True, text=True, timeout=40)
        assert r.returncode == 0, f"dvc {' '.join(args)} failed: {r.stderr[-300:]}"
    theirs = yaml.safe_load((real / "data.csv.dvc").read_text(encoding="utf-8"))["outs"][0]
    mine_dir = tmp_path / "mine"
    mine_dir.mkdir()
    (mine_dir / "data.csv").write_bytes(payload)
    mine = read_pointer(write_pointer(mine_dir / "data.csv"))
    assert mine == {"md5": theirs["md5"], "size": theirs["size"], "path": theirs["path"]}, f"Your pointer {mine} differs from the one dvc add wrote: {theirs}."
