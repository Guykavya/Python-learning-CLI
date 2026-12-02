# Characters, words or subwords?

Chapter sections 1.1 to 1.4. The chapter measured three tokenisations of the same text (the Python language reference, a contiguous
50,000-character chunk that none of the tokenisers was trained on):

| tokenisation | vocabulary size | tokens for 50,000 characters | characters per token |
|---|---|---|---|
| characters | 96 | 50,000 | 1.00 |
| BPE, 100 merges | 196 | 29,119 | 1.72 |
| BPE, 400 merges | 496 | 20,035 | 2.50 |
| words | 3,519 | 11,899 | 4.20 |

and, for the word tokeniser built on the first half of the text, an out-of-vocabulary rate of **3.79%** on the second half even with
the full vocabulary (13.62% with the 500 most frequent words).

Answer in `answer.md`, in your own words:

1. Which tokenisation gives the shortest sequences, and which the smallest vocabulary? Why do the two always pull in opposite
   directions?
2. What does a large vocabulary cost the **model** (name the two layers whose size grows with `V`)? What does a long sequence cost it
   (think of attention's `T × T` score matrix and of the context window)?
3. What happens to a word the word tokeniser has never seen, and why is this worse than it sounds? Why can BPE and the character
   tokeniser never produce `<unk>` on text made of known characters?
4. Why do production tokenisers work on **bytes** rather than characters?
5. You are building a model for source code in many programming languages, with a context window of 2,048 tokens. Which of the three
   would you choose, and roughly how would you pick the number of merges?

## Example

A good answer to part 1 might start: "Characters give the smallest vocabulary (96) but the longest sequences (one token per
character). Every merge adds one symbol to the vocabulary and ..."

## After you answer

Compare with the model answer and tick the checklist.
