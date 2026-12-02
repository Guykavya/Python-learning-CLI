## Walk-through

The whole story is one chain-rule product. In a plain RNN every backward step multiplies by `diag(1 - h²) W_hh`, so the gradient
decays (or explodes) exponentially with distance; the table shows 1e-22 after 79 steps. The LSTM adds a path along which the gradient
is multiplied only by the forget gate. At initialisation that gate is about 0.5, which still decays exponentially (1e-17), but a
positive forget bias moves it towards 1 and the gradient survives (1e-7). What the gates buy is the *ability* to keep memory; whether
training finds and uses it is a separate question, which the chapter's memory experiment answers.
