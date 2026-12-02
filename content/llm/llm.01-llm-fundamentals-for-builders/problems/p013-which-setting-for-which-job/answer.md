## Model answer

**One line per job**

1. Invoice extraction: **low** (0 to 0.2); top-p left at its default. You want the same, most likely answer, and a validator on the JSON.
2. Fixing code: **low to moderate** (0 to 0.4). Creative leaps are bugs.
3. Product names: **moderate to high** (0.8 to 1.2), top-p around 0.9 to cut absurd tokens. Variety is the point.
4. Ticket classification: **low** (0). One label from a fixed list; consistency matters.
5. Bedtime story: **moderate to high** (0.8 to 1.0). Variety and surprise are wanted.
6. Judge model: **low** (0). The judge must score the same answer the same way every time, or your evaluation numbers move for no reason.

**Two in more detail.** *Classification (4)*: the output space is a short fixed list, so any randomness can only add errors; temperature 0 plus a check that the label is one of the allowed values gives consistent behaviour, and a disagreement between two runs becomes a signal that the ticket is ambiguous. *Product names (3)*: at temperature 0 the model returns its single most likely list, and a second call returns the same names: you paid for one idea. Moderate temperature trades **consistency** for **diversity**; top-p limits the damage by cutting the long tail of unlikely tokens, and you pick from the ten names, so a weak one costs nothing.

**To the teammate.** Low temperature makes the model more **consistent**, not more **truthful**: it will repeat the same wrong answer every time. Temperature 0 is also **not a guarantee** of identical text on a real provider (the arithmetic, batching and model updates can change the output), so you still need validation of the output and evaluation on examples. For **unit tests** of your own code do not call a model at all: use a scripted fake with fixed replies, so the test checks your code, is free and is deterministic.

**Checklist: your answer should mention**
- [ ] low temperature for extraction, classification and judging; low to moderate for code
- [ ] moderate to high temperature (with a top-p limit) for brainstorming and creative text
- [ ] ★ diversity costs consistency (and consistency costs diversity): say which one the job needs
- [ ] ★ temperature 0 is more consistent, **not** truthful, and **not** a guarantee of identical output
- [ ] unit tests use a **fake** model; real behaviour is checked by validation and evaluation

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
