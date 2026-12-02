## Hint 1

Two passes: first count, for every masked line, on how many pages it appears (use a `set` of the page's lines so repeats on one page count once); then rebuild each page without the lines whose masked form is boilerplate.

## Hint 2

```text
key(line) = re.sub(r"\d+", "#", line.strip())
counts[key] += 1 for each distinct non-empty line of each page;  boiler = {key: count / len(pages) >= min_fraction}
page -> "\n".join(line for line in page.splitlines() if key(line) not in boiler)
```
