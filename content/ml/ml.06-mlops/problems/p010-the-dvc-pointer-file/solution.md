## Approach

A `.dvc` file is the pointer of the content-addressed idea from the previous problem: a hash, a size and a name, in YAML so that git can
diff it. The hash is the plain MD5 of the bytes, so reading the file in binary mode is all it takes. We write the five lines with an
f-string (the format is fixed) and read them back with `yaml.safe_load`; `size` stays a number because YAML reads `129238` as an int.

## Code

```python
def write_pointer(path):
    path = pathlib.Path(path)
    data = path.read_bytes()
    text = f"outs:\n- md5: {hashlib.md5(data).hexdigest()}\n  size: {len(data)}\n  hash: md5\n  path: {path.name}\n"
    pointer = pathlib.Path(str(path) + ".dvc")
    pointer.write_bytes(text.encode("utf-8"))
    return pointer


def read_pointer(dvc_file):
    with open(dvc_file, encoding="utf-8") as f:
        out = yaml.safe_load(f)["outs"][0]
    return {"md5": out["md5"], "size": int(out["size"]), "path": out["path"]}
```

## Complexity

`O(size)` to hash; the pointer is a few dozen bytes whatever the size of the data.

## Another way

`yaml.safe_dump({"outs": [{"md5": ..., "size": ..., "hash": "md5", "path": ...}]}, sort_keys=False)` writes the same structure without
hand-written text, but the key order and the quoting are then up to the library; a hand-written f-string keeps the file byte for byte
equal to DVC's. Writing with `write_bytes` avoids the newline translation of text mode on Windows (a CRLF pointer would still parse, but
it would differ from DVC's).
