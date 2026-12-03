## Approach

Collect the contents of the wheel in a dict `{path: bytes}`: the learner's files, then `METADATA` and `WHEEL`. Build the
`RECORD` text from that dict (one line per file, plus the line for `RECORD` itself without hash and size), add it to the
dict **last**, and write the dict to a zip held in memory with `io.BytesIO`.

## Code

```python
import base64
import hashlib
import io
import zipfile


def record_hash(data):
    digest = hashlib.sha256(data).digest()
    return "sha256=" + base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def make_wheel(files, name, version):
    dist_info = f"{name}-{version}.dist-info"
    contents = {path: text.encode("utf-8") for path, text in files.items()}
    contents[f"{dist_info}/METADATA"] = (
        f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n"
    ).encode("utf-8")
    contents[f"{dist_info}/WHEEL"] = (
        "Wheel-Version: 1.0\nGenerator: handmade\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
    ).encode("utf-8")
    lines = [f"{path},{record_hash(data)},{len(data)}" for path, data in contents.items()]
    lines.append(f"{dist_info}/RECORD,,")
    contents[f"{dist_info}/RECORD"] = ("\n".join(lines) + "\n").encode("utf-8")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as wheel:
        for path, data in contents.items():
            wheel.writestr(path, data)
    return buffer.getvalue()
```

## Complexity

O(total size of the files): one hash and one write per file.

## Another way

Write the zip with `ZipFile.writestr` in a fixed order and with a fixed timestamp (a `ZipInfo` with
`date_time=(1980, 1, 1, 0, 0, 0)`) so that the same input always gives the same bytes: a **reproducible build**.
A real backend also adds `entry_points.txt`, the licence files and the tags it computed. Section 10.4 of the chapter
shows that an installer does **not** check the hashes of `RECORD` when installing, so a correct `RECORD` is about
honesty and about uninstalling, not about security.
