## Hint 1

Three parts: choose a tag the document does not contain (a loop), build the system prompt from the tag, build the user message from the tag and the document. Where must the instructions live, and where the data?

## Hint 2

```text
while True: tag = f"doc-{rng.getrandbits(32):08x}"; if neither <tag> nor </tag> in document: break
system = the fixed sentence with the tag;  content = f"<{tag}>\n{document}\n</{tag}>\n\nExtract the invoice as JSON."
```
