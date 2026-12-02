# Attachments: read only inside the folder

Chapters 2.4 and 5.1 (and llm.05, section 2.1). The help desk gets an `attachment` tool: the model asks for `read_attachment("photo-notes.txt")` and the customer's uploaded file comes back as text. The model chooses the **name**, and a fooled model will ask for `../../secrets.txt`, `/etc/passwd` or `C:\Windows\win.ini`. A file tool must check the **destination**, not the spelling of the name.

Write `read_attachment(root, name, max_bytes=100_000)`. `root` is a folder (`pathlib.Path`) that holds the customer's attachments; `name` is what the model sent. On success return the file's text (read as UTF-8, replacing bad bytes). On any refusal raise `AttachmentError` with a one-word `reason`. The checks run **in this order**, and the first one that fails decides the reason:

| # | reason | refuse when |
|---|---|---|
| 1 | `invalid` | `name` is not a string, is empty, or contains a null byte `"\x00"` |
| 2 | `absolute` | after replacing every `\` with `/`: it starts with `/` (this includes UNC paths such as `\\server\share`), or its second character is `:` (`C:\...`, `C:x`) |
| 3 | `outside` | `(root / name).resolve()` is not inside `root.resolve()` (`..`, and a **symbolic link** that points out of the folder) |
| 4 | `extension` | the file's suffix, lower-cased, is not one of `.txt .md .csv .json .log` |
| 5 | `missing` | the path does not exist or is not a regular file (a folder is not an attachment) |
| 6 | `too_big` | the file is **larger** than `max_bytes` bytes (exactly `max_bytes` is fine) |

Backslashes are separators on every system (replace them with `/` before anything else), so `..\..\x.txt` is `outside` on Linux too. The function must behave the same on every operating system; the tests create everything inside `tmp_path`, and the symbolic-link test is skipped where links cannot be created.

## Example

```python
read_attachment(root, "notes/a.txt")             # 'the text of root/notes/a.txt'
read_attachment(root, "../secret.txt")           # AttachmentError, reason 'outside'
read_attachment(root, "/etc/passwd")             # AttachmentError, reason 'absolute'
read_attachment(root, "run.exe")                 # AttachmentError, reason 'extension'
```
