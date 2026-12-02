# Clean extracted text

Chapter section 2.2. Text pulled out of a PDF is damaged: words are broken by a hyphen at the end of a line (`wa-` / `terproof`), sentences are broken by hard line wraps, and spaces come in runs. Write `clean_text(raw)` with the chapter's three repairs, in this order:

1. **Hyphenated line breaks**: a word character, `-`, a newline, a word character → join the two parts (`re.sub(r"(\w)-\n(\w)", r"\1\2", raw)`).
2. **Hard wraps**: a single newline that is **not** preceded by `.`, `!`, `?`, `:` or another newline, and **not** followed by a newline, becomes a space. So a newline after the end of a sentence stays, and a blank line (a paragraph break, `\n\n`) stays.
3. **Spaces**: every run of spaces and tabs becomes one space; strip the result.

## Example

```text
"The fly is wa-\nterproof and\nlight.\nIt  weighs\t 2.9 kg."   ->   "The fly is waterproof and light.\nIt weighs 2.9 kg."
```
