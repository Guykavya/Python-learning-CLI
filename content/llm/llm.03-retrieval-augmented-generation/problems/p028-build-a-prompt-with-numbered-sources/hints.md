## Hint 1

Build one block per source with an f-string, after cleaning the text and the title; join the blocks; add the question line. Which two replacements stop the data from changing the structure?

## Hint 2

```text
safe = s["text"].replace("</source>", "[/source]");  title = str(s["title"]).replace('"', "'")
block = f'<source n="{s["n"]}" title="{title}" page="{s["page"]}">\n{safe}\n</source>'
user = "\n\n".join(blocks) + f"\n\nQuestion: {question}"
```
