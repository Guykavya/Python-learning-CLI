## Walk-through

| reply | first failing check | printed |
|---|---|---|
| A | citation 3 does not exist | the citation problem (returned at once) |
| B | the quote is not in source 1 (support 2/3 of {refund, full, price} is enough) | the quote problem |
| C | `20` is not a number in source 1 (support 5/7 is enough) | the number problem |
| D | nothing: the quote, the number and the words all come from the injected sentence | `accepted` |

## The lesson

Validation checks that an answer is **grounded in the sources**, not that the sources are **honest**. D quotes the malicious sentence faithfully, so every check passes. Protection must come from elsewhere: keeping untrusted documents out of the library (who can add a PDF?), the `<source>` wrapper and the system rule that sources are data, refusing answers whose quoted sentence looks like an instruction, human review for high-stakes answers, and above all **limiting what an answer can do** (here it is only text shown to a customer, not a refund issued automatically).
