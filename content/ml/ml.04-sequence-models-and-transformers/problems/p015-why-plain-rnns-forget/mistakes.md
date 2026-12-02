- Blaming only tanh. The weight matrix matters as much: a tuned `W_hh` (spectral radius 1) keeps the plain RNN's gradient alive far
  longer, and a linear or ReLU RNN has no tanh yet still vanishes or explodes.
- Saying the LSTM "never forgets". At default initialisation it forgets half its cell per step.
- Putting the forget gate in the first quarter of the bias. PyTorch's order is `i, f, g, o`; the first quarter is the input gate.
- Treating the ratio as a test result after training. It measures whether a signal can arrive at the start, nothing more.
- Forgetting the exploding side: the same product can grow, and clipping is the cure.
