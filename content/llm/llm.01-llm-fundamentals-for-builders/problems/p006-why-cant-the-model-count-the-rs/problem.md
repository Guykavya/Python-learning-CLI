# Why can't the model count the r's?

Chapters 2 and 7.2. This problem is the module's `explain` assessment. A colleague tries a chatbot: *"How many r's are in strawberry?"* The model answers **2**. The colleague says: "It is supposed to be intelligent, but it cannot count to three. Is it broken?"

What the chapter shows:

```text
letters r in 'strawberry': 3 (by code, always right)
48271 * 69313 = 3345807823 (by code, always right)
what a model with a small vocabulary actually sees: ['48', '##27', '##1', '*', '69', '##31', '##3', 'and', 'strawberry']
```

and the BPE experiment of section 2.2: after training, the sentence "the tokenizer reads tokens" (23 letters) is only 4 tokens, but "quantum chromodynamics" (21 letters) is 21 tokens.

Write a reply (about 150 to 250 words) in `answer.md` that

1. explains **why** the model can get this wrong (what it reads and writes, and what that means for letters and digits);
2. says whether it is "broken" and what kind of tasks this affects;
3. says **what to do instead**, in a real program, so the answer is right every time.
