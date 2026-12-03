# Project: build a wheel by hand

A wheel is a zip file with rules (chapter section 10). Write `make_wheel(files, name, version)`, which returns the
**bytes** of a valid pure-Python wheel.

- `files` is a dict `{path inside the wheel: text}`, such as `{"tinyhello/__init__.py": "def hello(): ..."}`. Write
  every text into the zip **encoded as UTF-8**. A text may be empty, and may contain non-ASCII characters.
- `name` has no hyphen (for example `tinyhello`), and `version` is a version text such as `0.0.1`.

**What the zip must contain**

1. Every file of `files`, at the path given, with exactly those bytes.
2. A folder `{name}-{version}.dist-info/` with three more files:
   - `METADATA`: lines `Metadata-Version: 2.1`, `Name: <name>` and `Version: <version>`.
   - `WHEEL`: lines `Wheel-Version: 1.0`, `Generator: handmade`, `Root-Is-Purelib: true` and `Tag: py3-none-any`.
   - `RECORD`: one line `path,sha256=<hash>,<size>` for **every** other file of the zip (your files, `METADATA` and
     `WHEEL`), and then the line `{name}-{version}.dist-info/RECORD,,` for itself, with an **empty hash and an empty size**.
3. **No duplicate names** in the zip, and no entries for folders.

**The hash** is the SHA-256 digest of the file's bytes, encoded as **URL-safe base64 with the `=` padding removed**,
and written as `sha256=` followed by the text. `<size>` is the number of bytes. The lines of `RECORD` are separated by
`\n`. (In section 5.3 this was the helper `record_hash`.)

**Example**

```python
data = make_wheel({"tinyhello/__init__.py": "def hello():\n    return 'hi'\n"}, "tinyhello", "0.0.1")
# bytes; zipfile.ZipFile(io.BytesIO(data)).namelist() ->
# ['tinyhello/__init__.py', 'tinyhello-0.0.1.dist-info/METADATA',
#  'tinyhello-0.0.1.dist-info/WHEEL', 'tinyhello-0.0.1.dist-info/RECORD']
```

The tests open the zip with `zipfile` and compute every hash themselves with `hashlib` and `base64`.
The order of the entries does not matter. The file name of the wheel (`tinyhello-0.0.1-py3-none-any.whl`) is not part
of this function; it is the one of problem p003.
