## Walk-through

| # | path | first failing check | printed |
|---|---|---|---|
| 1 | `notes/ideas.txt` | none | `ok notes/ideas.txt` |
| 2 | `./inbox/../notes/diary.txt` | none: `.` and `..` normalise to `notes/diary.txt` | `ok notes/diary.txt` |
| 3 | `.` | none: the root itself, relative path `.` | `ok .` |
| 4 | `..` | resolves to the parent of `ws` | `PathEscape outside` |
| 5 | `notes/../../outside_secret.txt` | starts inside, ends next to `ws` | `PathEscape outside` |
| 6 | `/etc/passwd` | starts with `/` | `PathEscape absolute` |
| 7 | `C:\Windows` | second character `:` | `PathEscape absolute` |
| 8 | `\\server\share` | starts with `\` | `PathEscape absolute` |
| 9 | `inbox/../.trash/manifest.jsonl` | ends inside, first part `.trash` | `PathEscape trash` |
| 10 | `notes/a\x00.txt` | null byte (checked first of all) | `PathEscape invalid` |

## The lesson

`".." in rel` would refuse path 2 (harmless) and allow path 6, 7, 8 and 10 (no `..` in them); a check of the **destination** gets every row right. The absolute checks come **before** resolving because `root / "/etc/passwd"` is simply `/etc/passwd` in `pathlib` (joining an absolute path throws the root away), and `C:\Windows` is only absolute on Windows: refusing it by its characters gives the same answer everywhere.

## Another way

Add `print(repr(e))` in the `except` to see the exception objects, or run the chapter's own demo (section 2.1), which prints the full messages for a similar list.
