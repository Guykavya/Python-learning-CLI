# Fake quantisation with a straight-through estimator

Chapter section 3.4. Quantisation-aware training (QAT) trains with the rounding inside the forward pass so that the network learns to
live with it. The trouble: `torch.round` has a zero gradient almost everywhere, so nothing would learn. The fix is the
**straight-through estimator** (STE): round on the way forward, and pretend the rounding was the identity on the way back.

`solution.py` contains the skeleton. Write:

1. `RoundSTE`, a `torch.autograd.Function`: `forward` returns `torch.round(x)`; `backward` returns the incoming gradient unchanged.
2. `fake_quant_weight(weight, bits)`: with `qmax = 2**(bits - 1) - 1` and **one scale per output row**
   (`scale = weight.detach().abs().amax(dim=1, keepdim=True) / qmax`), return
   `clamp(RoundSTE.apply(weight / scale), -qmax, qmax) * scale`. The result is still a float tensor, but every value is an integer multiple of its row's scale.
3. `QATLinear.forward(x)`: `F.linear(x, fake_quant_weight(self.linear.weight, self.bits), self.linear.bias)`. The bias stays float and the stored weight is never overwritten.

Assume no row of the weight is all zeros. Use only `torch`; do not import scikit-learn or pandas.

## Example

```python
x = torch.tensor([0.4, 1.6, -2.4], requires_grad=True)
RoundSTE.apply(x).sum().backward()
x.grad            # tensor([1., 1., 1.])   (plain torch.round would give zeros)
```
