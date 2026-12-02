## Hint 1

Read the table one row at a time and ask "what did the extra vocabulary buy?". Where in a model does `V` appear as a dimension of a
weight matrix? Where does `T` appear?

## Hint 2

For part 3 think of the sentence "the RuntimeError was raised": what does the model receive if `RuntimeError` is not in the word
vocabulary? For BPE, what is the worst case encoding of a completely new word?

## Hint 3

Structure: (1) the trade-off in one sentence with two numbers from the table; (2) two layers that scale with `V`, two costs that scale
with `T`; (3) `<unk>` loses information, BPE falls back to characters; (4) 256 bytes; (5) a choice plus how you would measure it.
