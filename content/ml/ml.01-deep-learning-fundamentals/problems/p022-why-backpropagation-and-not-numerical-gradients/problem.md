# Why backpropagation and not numerical gradients

Chapter sections 6.1, 6.3 and 6.8. In section 6.8 the chapter timed both ways of getting the gradient of a `[64, 32, 16, 10]` tanh
network on a batch of 8 digits (2,778 parameters). On the machine that wrote the chapter, backpropagation took 0.21 ms and the
central-difference gradient 193 ms, about 900 times slower (timings are machine-specific; the ratio is what matters).

Write an explanation (about 250–350 words) in `answer.md`. Cover:

1. what backpropagation **is**, in one sentence, and which rule of calculus it applies;
2. why its cost is a **small multiple of one forward pass**, whatever the number of parameters: what is **reused**;
3. how many forward passes the central-difference gradient needs for `P` parameters, and what that means for a model with 100 million;
4. why we **still keep** the numerical gradient in the toolbox, and under which conditions it is trustworthy
   (precision, `eps`, network size, ReLU kinks);
5. what backpropagation pays **instead** of compute.

## Example

A good opening sentence: "Backpropagation computes every partial derivative of the loss in one sweep from the output back to the input."

## After you answer

Compare with the model answer and tick the checklist.
