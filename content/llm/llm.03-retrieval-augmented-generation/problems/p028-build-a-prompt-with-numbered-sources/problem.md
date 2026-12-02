# Build a prompt with numbered sources

Chapter section 7.1. The model must be able to say **which** source supports each statement, and must not mistake a source's text for instructions. Write the chapter's `build_prompt(question, sources)` returning `(system, messages)`; the system prompt `SYSTEM_PROMPT` is given in `starter.py`.

- `sources` is a list of dicts `{"n", "title", "page", "text"}`;
- each source becomes a block `<source n="{n}" title="{title}" page="{page}">\n{text}\n</source>`, where in the text every `</source>` is replaced by `[/source]` (a source cannot close its own wrapper), and in the title every `"` is replaced by `'` (a title cannot break out of its attribute);
- the blocks are joined with a blank line (`"\n\n"`), followed by `"\n\nQuestion: {question}"`: the question comes **after** the data, outside every block;
- return `(SYSTEM_PROMPT, [{"role": "user", "content": that text}])`.

## Example

```text
<source n="1" title="Refunds" page="2">
Refunds are paid within 7 business days.
</source>

Question: How long does a refund take?
```
