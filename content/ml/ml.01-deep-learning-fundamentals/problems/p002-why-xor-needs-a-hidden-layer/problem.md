# Why XOR needs a hidden layer

Chapter sections 1.1 and 1.2. On the four XOR points, logistic regression predicted `[0 0 0 0]` (accuracy 0.5). A network with two
hand-chosen hidden units (an "OR" unit and an "AND" unit, with a step activation) solved it exactly. And two linear layers with nothing
between them turned out to equal **one** linear layer with weight `W1 @ W2`.

Write an explanation (about 150-250 words) in `answer.md`. Cover:

1. what kind of **decision boundary** a logistic regression (or any single linear layer) can draw, and why no such boundary separates
   the XOR points `(0,0), (1,1)` (class 0) from `(0,1), (1,0)` (class 1);
2. why stacking linear layers **without** an activation does not help (write the algebra in one line);
3. what the **activation** between the layers changes, using the chapter's OR/AND hidden units: what do the four points become in the
   hidden space `(OR, AND)`, and why is the problem easy there?

## Example

A good answer to point 2 starts like: "Two linear layers compute `(X W1 + b1) W2 + b2`, which is ..."

## After you answer

Compare with the model answer and tick the checklist.
