# The shapes of `nn.RNN` and `nn.LSTM`

Chapter section 5.5. Recurrent layers return two things: `out`, one vector per time step of the **last** layer, and `h_n` (and for the
LSTM `c_n`), the **final** state of **every** layer and direction. With `batch_first=True` only the input and `out` put the batch first;
`h_n` always has the layer axis first.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch
from torch import nn

torch.manual_seed(0)
x = torch.randn(4, 7, 5)                                  # (B, T, D) = (4, 7, 5)

rnn = nn.RNN(5, 3, num_layers=2, batch_first=True)
out, h = rnn(x)
print("rnn", tuple(out.shape), tuple(h.shape))

birnn = nn.RNN(5, 3, num_layers=2, batch_first=True, bidirectional=True)
out, h = birnn(x)
print("bi-rnn", tuple(out.shape), tuple(h.shape))

lstm = nn.LSTM(5, 3, num_layers=2, batch_first=True, bidirectional=True)
out, (h, c) = lstm(x)
print("bi-lstm", tuple(out.shape), tuple(h.shape), tuple(c.shape))
print("weight_ih_l0", tuple(lstm.weight_ih_l0.shape), "| weight_ih_l1", tuple(lstm.weight_ih_l1.shape))

seq_first = nn.LSTM(5, 3)                                 # batch_first=False (the default!)
out, (h, c) = seq_first(x)
print("lstm, batch_first=False", tuple(out.shape), tuple(h.shape))

print("parameters of nn.LSTM(5, 3):", sum(p.numel() for p in nn.LSTM(5, 3).parameters()))
```

Reminders: a bidirectional layer runs a second RNN backwards and **concatenates** the two outputs; layer 2 reads layer 1's `out`; an
LSTM stacks its four gates (`i, f, g, o`) in its weight matrices, so `weight_ih_l0` has `4H` rows; each layer has two bias vectors.

## Example

`nn.GRU(10, 4, batch_first=True)` on an input `(2, 9, 10)` returns `out` `(2, 9, 4)` and `h_n` `(1, 2, 4)`.

## After you answer

Which of these models may be used for next-character prediction, and which may not? (Chapter section 5.5.)
