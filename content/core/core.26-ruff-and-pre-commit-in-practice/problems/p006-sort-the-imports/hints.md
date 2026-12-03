## Hint 1

Break the problem in steps: (1) read each line and find its module, (2) decide its group, (3) remove duplicates,
(4) sort inside each group, (5) join the groups with an empty string. For the sort inside a group, the two kinds of
line (`import` and `from`) must not mix: what simple sort key makes every `import` line come before every `from`
line, and then orders by the lowercase module name?

## Hint 2

```
for each line (skip blank ones): tokens = line.split()
    kind = tokens[0]                  # "import" or "from"; anything else -> ValueError
    module = tokens[1]
    top = module.split(".")[0]
    group = 0 if top in stdlib else 1 if top in third_party else 2
    skip the line if it was seen already; else groups[group].append((kind != "import", module.lower(), line))
for each non-empty group: sorted(group) by (is_from, module.lower())  -- stable, so use key=, not the whole tuple
out = lines of group 0, then "" and lines of group 1, then "" and group 2 (skipping empty groups)
```
