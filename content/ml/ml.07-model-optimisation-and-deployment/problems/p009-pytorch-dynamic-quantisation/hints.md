## Hint 1

The function you need is already imported in the starter. Which three things does it need: the model, the set of layer types to
convert, and a data type?

## Hint 2

Which layer type is it (`nn.Linear`) and which integer type means signed 8 bits in PyTorch quantisation (`torch.qint8`)? Pass the
layer types as a **set**.

## Hint 3

```text
return quantize_dynamic(model, {nn.Linear}, dtype=torch.qint8)
```
