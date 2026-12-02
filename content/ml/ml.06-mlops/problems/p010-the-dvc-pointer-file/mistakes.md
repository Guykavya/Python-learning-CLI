- **Reading the data in text mode** (`read_text`) to hash it: line endings are translated and your md5 differs from DVC's for any
  file with `\r\n`.
- **`sha256` instead of `md5`**: DVC 3 uses MD5 in `hash: md5` pointers. Our content store used SHA-256 only for teaching.
- **The full path in `path:`**: the pointer sits next to the data, so only the file name belongs there.
- **Writing the pointer with `write_text` on Windows**: `\n` becomes `\r\n`; write bytes (or `newline=""`).
- **`size` left as the string `"8"`** after reading: `yaml.safe_load` already gives an int; do not convert it to `str`.
- **Reading `outs` as a dict**: `outs` is a **list** of entries (one per tracked output); take the first.
