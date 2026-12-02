## Hint 1

Which `hashlib` function gives the MD5 of some bytes? Which way of reading the file gives you the raw bytes, so that `\r\n` stays
`\r\n`?

## Hint 2

The format is five fixed lines: build the text with one f-string and write it as UTF-8. For `read_pointer`, `yaml.safe_load` gives a
dict with a list under `"outs"`. Which element of the list do you need?

## Hint 3

```text
data = file bytes
text = "outs:\n- md5: {md5}\n  size: {len(data)}\n  hash: md5\n  path: {file name}\n"
write text to path + ".dvc"; return its Path
read_pointer: out = yaml.safe_load(file)["outs"][0]; return {md5, int(size), path}
```
