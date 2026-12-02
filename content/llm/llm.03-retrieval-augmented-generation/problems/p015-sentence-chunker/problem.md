# Sentence chunker

Chapter section 4.1. A chunk that ends in the middle of a sentence holds half a fact. Write the chapter's `chunk_sentences(text, max_chars, overlap_sentences=0)` (the chapter's `split_sentences` is given in `starter.py`):

- split the text into sentences; walk them in order, collecting a **current** group;
- before adding a sentence, if the group is not empty and `" ".join(group + [sentence])` would be **longer than** `max_chars`, close the group as a chunk (`" ".join(group)`) and start a new group that keeps the **last `overlap_sentences` sentences** of the closed one (none when `overlap_sentences` is 0);
- then add the sentence; at the end, close the last group if it is not empty.

So a chunk never cuts a sentence, and a single sentence longer than `max_chars` becomes a chunk of its own.

## Example

```text
"A one. B two. C three. D four."  max_chars 13
overlap 0 -> ["A one. B two.", "C three.", "D four."]
overlap 1 -> ["A one. B two.", "B two. C three.", "C three. D four."]
```
