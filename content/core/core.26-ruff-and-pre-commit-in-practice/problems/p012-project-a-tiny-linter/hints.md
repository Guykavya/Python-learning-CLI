## Hint 1

Split the work into three small pieces you can test one at a time: (1) a function that finds **all** the raw
findings of a file, with no thought about settings, (2) the `select` / `ignore` decision, (3) the `noqa` decision.
Then `lint` is a loop over the raw findings that drops the ones that are off or suppressed, and sorts the rest. Which
rule needs to look at the whole file and not only at one line? What do you collect while reading the lines, and when
can you decide?

## Hint 2

```
find_violations(lines, line_length):
    for each line (number from 1): E501 if len(line) > limit ; W291 if rstrip() differs and the stripped text is not empty
                                   E711 via re.search(r"(==|!=)\s*None\b") ; imports: collect (line, column, name)
    code_text = the non-import lines with comments cut off (quote-aware)
    for each collected import: if no whole-word match in code_text -> F401
lint(): for each finding: skip if not is_selected ; skip if noqa is "all" or the code is in the noqa set ; sorted(result)
```
