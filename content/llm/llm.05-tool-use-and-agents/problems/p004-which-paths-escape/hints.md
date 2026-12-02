## Hint 1

The checks run in a fixed order and the **first** one that fails decides the reason word: null byte or not a string (`invalid`), then the first characters (`absolute`), then where the resolved path ends up (`outside`), then whether it is in `.trash` (`trash`). For each path, ask the questions in that order.

## Hint 2

```text
"/etc/passwd"           starts with "/"           -> absolute
"C:\Windows"            second character is ":"   -> absolute
"\\server\share"        starts with "\"           -> absolute
".."                    resolves to the parent    -> outside
"./inbox/../notes/..."  resolves to root/notes/diary.txt -> ok notes/diary.txt
"."                     resolves to the root; relative_to(root) is "."
```
Path 9 starts inside and **stays** inside, but its first part after resolving is `.trash`.
