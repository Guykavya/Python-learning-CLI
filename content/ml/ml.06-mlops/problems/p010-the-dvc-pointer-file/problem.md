# The .dvc pointer file

Chapter section 3.2. When you run `dvc add data/customers.csv`, DVC leaves a tiny text file `data/customers.csv.dvc` next to the data.
This file, not the data, goes into git. In the chapter it looked like this:

```yaml
outs:
- md5: dfe7cc9a58bb57990f6f9de7daf5e41c
  size: 129238
  hash: md5
  path: customers.csv
```

`md5` is the **plain MD5 of the file's bytes** (no line-ending conversion), `size` the number of bytes, `path` the **file name**
(without folders). Write two functions (`hashlib` and `yaml` are imported for you):

- `write_pointer(path)`: compute the MD5 and the size of the file `path`, write the pointer to `path + ".dvc"` (for `data/x.csv`:
  `data/x.csv.dvc`) in **exactly** the five-line format above, with one `\n` at the end of every line, using UTF-8, and return the
  `pathlib.Path` of the pointer file;
- `read_pointer(dvc_file)`: parse a pointer file with `yaml.safe_load` and return `{"md5": ..., "size": ..., "path": ...}`, where
  `size` is an `int`.

One test also runs the real `dvc add` (the `dvc` program next to your Python, in a throw-away folder) and checks that your pointer
agrees with DVC's. If `dvc` is not installed, only that test is skipped.

## Example

```python
>>> pathlib.Path("tiny.csv").write_bytes(b"a,b\n1,2\n")
>>> write_pointer("tiny.csv")
PosixPath('tiny.csv.dvc')
>>> print(open("tiny.csv.dvc").read(), end="")
outs:
- md5: e5ebd4c02cefbe7955977c67ada242b7
  size: 8
  hash: md5
  path: tiny.csv
```
