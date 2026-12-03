import base64
import hashlib
import io
import zipfile

from solution import make_wheel

# These tests do not import the learner's hash helper: they recompute every hash with hashlib and base64.
# Hand-worked facts used below:
#   - the SHA-256 of empty bytes in URL-safe base64 without padding is 47DEQpj8HBSa-_TImW-5JCeuQeRkm5NMpJWZG3hSuFU
#     (the value of chapter section 5.3), and its size is 0
#   - the text used in test_non_ascii_text_uses_utf8_bytes has 36 characters but 41 UTF-8 bytes
#     (e-acute takes 2 bytes, the arrow 3 and the check mark 3, so 3 characters add 1 + 2 + 2 = 5 extra bytes),
#     so a size written with len(text) would be wrong; the test computes the size from the encoded bytes.
EMPTY_HASH = "sha256=47DEQpj8HBSa-_TImW-5JCeuQeRkm5NMpJWZG3hSuFU"

FILES = {
    "tinyhello/__init__.py": "def hello():\n    return 'hi from a hand-made wheel'\n",
    "tinyhello/util.py": "VALUE = 42\n",
}


def digest(data):
    raw = hashlib.sha256(data).digest()
    return "sha256=" + base64.urlsafe_b64encode(raw).decode().rstrip("=")


def open_wheel(blob):
    assert isinstance(blob, bytes), f"make_wheel must return bytes, got {type(blob).__name__}. Use buffer.getvalue() of the BytesIO."
    return zipfile.ZipFile(io.BytesIO(blob))


def record_lines(z, dist):
    text = z.read(f"{dist}/RECORD").decode("utf-8")
    return [line for line in text.splitlines() if line]


def test_returns_a_valid_zip():
    blob = make_wheel(FILES, "tinyhello", "0.0.1")
    with open_wheel(blob) as z:
        assert z.testzip() is None, "The bytes must be a valid zip file (use zipfile.ZipFile on an io.BytesIO and close it before getvalue())."


def test_names_and_dist_info_folder():
    with open_wheel(make_wheel(FILES, "tinyhello", "0.0.1")) as z:
        names = z.namelist()
    dist = "tinyhello-0.0.1.dist-info"
    want = {"tinyhello/__init__.py", "tinyhello/util.py", f"{dist}/METADATA", f"{dist}/WHEEL", f"{dist}/RECORD"}
    assert set(names) == want, f"Got {sorted(names)}. Expected your files plus {dist}/METADATA, WHEEL and RECORD (no folder entries)."
    assert len(names) == len(set(names)), f"Duplicate names in the zip: {names}. Every path must appear once."


def test_user_files_have_the_exact_bytes():
    with open_wheel(make_wheel(FILES, "tinyhello", "0.0.1")) as z:
        for path, text in FILES.items():
            assert z.read(path) == text.encode("utf-8"), f"{path} was not written with the exact UTF-8 bytes of the text."


def test_metadata_lines():
    with open_wheel(make_wheel(FILES, "tinyhello", "0.0.1")) as z:
        lines = z.read("tinyhello-0.0.1.dist-info/METADATA").decode().splitlines()
    assert "Name: tinyhello" in lines, f"METADATA lines: {lines}. It needs a line 'Name: tinyhello'."
    assert "Version: 0.0.1" in lines, f"METADATA lines: {lines}. It needs a line 'Version: 0.0.1'."
    assert any(line.startswith("Metadata-Version:") for line in lines), f"METADATA lines: {lines}. It needs a 'Metadata-Version: 2.1' line."


def test_wheel_file_lines():
    with open_wheel(make_wheel(FILES, "tinyhello", "0.0.1")) as z:
        lines = z.read("tinyhello-0.0.1.dist-info/WHEEL").decode().splitlines()
    assert "Tag: py3-none-any" in lines, f"WHEEL lines: {lines}. It needs the line 'Tag: py3-none-any'."
    assert "Wheel-Version: 1.0" in lines, f"WHEEL lines: {lines}. It needs 'Wheel-Version: 1.0'."
    assert "Root-Is-Purelib: true" in lines, f"WHEEL lines: {lines}. It needs 'Root-Is-Purelib: true'."


def check_record(blob, name, version):
    dist = f"{name}-{version}.dist-info"
    with open_wheel(blob) as z:
        names = z.namelist()
        lines = record_lines(z, dist)
        listed = {}
        for line in lines:
            path, hash_text, size = line.rsplit(",", 2)
            assert path not in listed, f"RECORD lists {path} twice."
            listed[path] = (hash_text, size)
        assert set(listed) == set(names), (
            f"RECORD lists {sorted(listed)} but the zip holds {sorted(names)}. Every file, including RECORD itself, needs one line.")
        for path in names:
            if path == f"{dist}/RECORD":
                assert listed[path] == ("", ""), (
                    f"The RECORD line of RECORD itself is {listed[path]}: it must be '{path},,' with an empty hash and an empty size.")
                continue
            data = z.read(path)
            assert listed[path][0] == digest(data), (
                f"Wrong hash for {path}: RECORD has {listed[path][0]!r}, expected {digest(data)!r}. "
                "Use SHA-256 of the BYTES, urlsafe_b64encode, no '=' padding, prefix 'sha256='.")
            assert listed[path][1] == str(len(data)), (
                f"Wrong size for {path}: RECORD has {listed[path][1]!r}, expected {len(data)}. Use len(bytes), not len(text).")
    return lines


def test_record_has_correct_hashes_and_sizes():
    check_record(make_wheel(FILES, "tinyhello", "0.0.1"), "tinyhello", "0.0.1")


def test_record_line_format():
    lines = check_record(make_wheel(FILES, "tinyhello", "0.0.1"), "tinyhello", "0.0.1")
    last = [line for line in lines if line.endswith("RECORD,,")]
    assert last == ["tinyhello-0.0.1.dist-info/RECORD,,"], f"RECORD self line(s): {last}. Expected exactly 'tinyhello-0.0.1.dist-info/RECORD,,'."
    for line in lines:
        if not line.endswith(",,"):
            path, hash_text, size = line.rsplit(",", 2)
            assert hash_text.startswith("sha256=") and "=" not in hash_text[len("sha256="):], f"{line!r}: the hash must start with sha256= and have no '=' padding."
            assert "+" not in hash_text and "/" not in hash_text, f"{line!r}: use the URL-safe alphabet (- and _), not + and /."


def test_empty_file():
    files = {"pkg/__init__.py": "", "pkg/py.typed": ""}
    blob = make_wheel(files, "pkg", "1.0")
    lines = check_record(blob, "pkg", "1.0")
    assert f"pkg/py.typed,{EMPTY_HASH},0" in lines, f"RECORD lines: {lines}. An empty file has size 0 and the hash {EMPTY_HASH}."
    with open_wheel(blob) as z:
        assert z.read("pkg/py.typed") == b"", "An empty text must give an empty file in the zip."


def test_non_ascii_text_uses_utf8_bytes():
    text = "def greet():\n    return 'héllo → ✓'\n"
    assert len(text.encode("utf-8")) > len(text), "(test setup) the text must have more bytes than characters"
    blob = make_wheel({"uni/__init__.py": text}, "uni", "2.0")
    lines = check_record(blob, "uni", "2.0")
    want = f"uni/__init__.py,{digest(text.encode('utf-8'))},{len(text.encode('utf-8'))}"
    assert want in lines, f"RECORD lines: {lines}. Expected {want!r}: hash and size are of the UTF-8 BYTES (size {len(text.encode('utf-8'))}, not {len(text)} characters)."
    with open_wheel(blob) as z:
        assert z.read("uni/__init__.py").decode("utf-8") == text, "The file must decode back to the same text with UTF-8."


def test_no_files_and_nested_folders():
    blob = make_wheel({}, "bare", "0.1")
    with open_wheel(blob) as z:
        assert sorted(z.namelist()) == ["bare-0.1.dist-info/METADATA", "bare-0.1.dist-info/RECORD", "bare-0.1.dist-info/WHEEL"], (
            f"Got {sorted(z.namelist())}. With no files the wheel still holds the three dist-info files.")
    check_record(blob, "bare", "0.1")
    nested = {"a/b/c/mod.py": "X = 1\n", "a/__init__.py": "", "a/b/__init__.py": ""}
    blob = make_wheel(nested, "deep", "1.2.3.post1")
    check_record(blob, "deep", "1.2.3.post1")
    with open_wheel(blob) as z:
        assert "deep-1.2.3.post1.dist-info/METADATA" in z.namelist(), "The dist-info folder is {name}-{version}.dist-info, with the version text as given."


def test_input_is_not_changed_and_result_is_repeatable():
    files = dict(FILES)
    first = make_wheel(files, "tinyhello", "0.0.1")
    assert files == FILES, "make_wheel must not add entries to the dict it receives (copy it into a new dict)."
    second = make_wheel(files, "tinyhello", "0.0.1")
    with open_wheel(first) as a, open_wheel(second) as b:
        assert {n: a.read(n) for n in a.namelist()} == {n: b.read(n) for n in b.namelist()}, "The same input must give the same contents."
