# Prompts are code: version and test them

Chapter section 2.3. A prompt edited in place by whoever last had an idea is a bug factory. Keep prompts in **one registry** with **version names**, render them with a tested function, and log the version (and a hash of the exact text) with every request.

Write `render_prompt(registry, version, **fields)` returning `{"version": version, "text": text, "sha256": hex_digest}`:

- `registry` is a dict `{version: template}`; templates use `str.format` placeholders like `{document}` (and `{{`/`}}` for literal braces);
- an unknown `version` raises `KeyError` whose message lists the known versions in sorted order (for example `"unknown prompt version 'extract-v9'; known: extract-v1, extract-v2"`);
- find the placeholder names with `string.Formatter().parse(template)`; a **missing** field raises `ValueError` naming it; an **unexpected** extra field also raises `ValueError` naming it (a typo in a field name must not be silently ignored);
- `text = template.format(**fields)`; `sha256 = hashlib.sha256(text.encode("utf-8")).hexdigest()`.

## Example

```text
registry = {"extract-v1": "Extract the invoice from: {document}"}
render_prompt(registry, "extract-v1", document="INV-1")
-> {"version": "extract-v1", "text": "Extract the invoice from: INV-1", "sha256": sha256("Extract the invoice from: INV-1")}
```
