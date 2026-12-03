## Hint 1

Split the job in two: (1) go through the lines with their line numbers and decide, for each, "ignore",
"warn" or "spec"; (2) turn the list of specs into TOML text. Which Python function gives you the number and
the text of each line at once? In which order do you strip the comment, strip spaces, and test for `-`?

## Hint 2

```
specs, warnings = [], []
for number, raw in enumerate(text.splitlines(), start=1):
    line = raw.strip()
    if line == "" or line starts with "#": continue
    cut the inline comment: find " #" or "\t#" in line, keep what is before it, strip again
    if line starts with "-":  warnings.append("line N: skipped '" + line + "'"); continue
    specs.append(line)

escape(s): replace "\\" with "\\\\" FIRST, then '"' with '\\"'
build the lines: [project], name, version, requires-python, then dependencies = [ ... ] or []
return "\n".join(lines) + "\n", warnings
```

A line such as `requests # note` has a space before `#`; a URL like `pkg @ https://x/y#egg=pkg` has none, so it is kept.
