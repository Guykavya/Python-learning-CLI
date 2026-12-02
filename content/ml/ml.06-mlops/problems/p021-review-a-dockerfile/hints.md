## Hint 1

Before any rule: how do you turn the text into a list of instructions, so that a `RUN` that spans three lines is one instruction and a
`#` line is not an instruction at all?

## Hint 2

Walk through the instructions **in order**, keeping a little state: the names of the stages seen so far, whether a `pip install` has
been seen yet, and the last `USER`. For the image tag, look at the last path component only (a registry port also contains a colon).

## Hint 3

```text
instructions = join continuation lines, drop comments/blank lines, (NAME.upper(), args)
for each instruction in order:
  FROM: image = first word; if no tag/latest and not a stage alias/digest/scratch -> base-not-pinned; remember the AS alias
  COPY/ADD (no --from): any source starting with / .. ~ -> model-outside-context; source "." or "./" before the first pip install -> code-before-requirements
  RUN: contains "pip install"/"pip3 install": mark seen; no --no-cache-dir -> pip-cache
  USER: remember the argument
after the loop: last USER missing or root/0 -> runs-as-root.   return sorted(found)
```
