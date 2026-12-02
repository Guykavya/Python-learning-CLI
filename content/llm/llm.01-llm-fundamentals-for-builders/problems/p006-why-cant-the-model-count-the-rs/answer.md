## Model answer

The model does not read letters. Before it sees any text, a **tokenizer** cuts the text into tokens: pieces such as whole common words, parts of words or a few digits, taken from a fixed vocabulary learned from data. A common word like "strawberry" may be a **single token**: one unit with no letters visible inside it, and the model only learned about its spelling indirectly, from text that talks about spelling. Asking "how many r's" asks about something *inside* a token. Numbers have the same problem: a long number is cut into arbitrary chunks (`48`, `27`, `1`), so digit by digit arithmetic is guesswork, not calculation.

It is not broken; it is **working on a different representation than the question assumes**. Tasks that depend on characters or exact arithmetic are the weak spot: counting letters, reversing a word, exact multiplication, checking a long number. The model can still be right sometimes, which makes the failures look random.

What to do: **do not ask the model to be a calculator; give it a calculator.** Let the model decide *what* to compute and let code do it: `"strawberry".count("r")` is 3, always. In an application that means a **tool** (a later module) or a plain function that runs the exact operation, and a **verification** step that checks any model answer that can be checked by code. Never ship an exact count, sum or spelling that came only from the model.

**Checklist: your answer should mention**
- [ ] ★ the model reads **tokens**, not letters (sub-word pieces from a vocabulary)
- [ ] "strawberry" can be one token: the model does not see characters inside it
- [ ] numbers are cut into odd chunks, so exact arithmetic is unreliable
- [ ] it is a property of the representation, not "stupidity"; affected tasks: counting letters, spelling, exact arithmetic
- [ ] ★ use **code or a tool** for exact tasks, and **verify** answers that can be checked

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
