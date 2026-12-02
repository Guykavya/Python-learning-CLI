# PyTorch dynamic quantisation

Chapter section 3.6. PyTorch can quantise the `Linear` layers of a trained model in one call: the weights are stored as int8, and the
activations are quantised on the fly at each call (that is the "dynamic" part, section 3.5).

Write `quantise_model(model)` that returns a **new** model in which every `nn.Linear` is replaced by a dynamic-quantised int8 layer,
using `torch.ao.quantization.quantize_dynamic`. The original model must stay unchanged.

The tests build a small float model (`64 -> 256 -> 10`) and check that:

- the saved size (`torch.save(model.state_dict())` into a `BytesIO`) is at least **3 times smaller**;
- the logits on 100 random inputs are within **0.1** of the float model's;
- the layers really are dynamic-quantised, the ReLU is untouched and the original model still holds float `Linear` layers.

Use `torch` only (no scikit-learn, pandas).

## Example

```python
model = nn.Sequential(nn.Linear(64, 256), nn.ReLU(), nn.Linear(256, 10)).eval()
q = quantise_model(model)
print(q[0])      # DynamicQuantizedLinear(in_features=64, out_features=256, dtype=torch.qint8, ...)
```
