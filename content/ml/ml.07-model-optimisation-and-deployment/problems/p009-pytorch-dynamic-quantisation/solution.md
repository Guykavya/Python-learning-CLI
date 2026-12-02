## Approach

`quantize_dynamic` walks the model, finds the layer types you list and replaces each with a quantised twin that holds int8 weights and
one scale. By default it works on a **copy** (`inplace=False`), so the float model survives for comparison. Dynamic quantisation needs
no calibration data: the input range is measured at every call.

## Code

```python
import torch
from torch import nn
from torch.ao.quantization import quantize_dynamic


def quantise_model(model):
    """A new model whose Linear layers use dynamic int8 quantisation. The original model is not changed."""
    return quantize_dynamic(model, {nn.Linear}, dtype=torch.qint8)
```

## Complexity

One pass over the weights at conversion time. At run time the matrix multiplication uses int8 weights; the file is about 4 times smaller
(a bit less for small models, because scales and names add a fixed overhead).

## Another way

Section 5.8 quantises the **ONNX file** with ONNX Runtime instead (`quantize_dynamic` of `onnxruntime.quantization`), which is the route
when the model is served from ONNX. For static quantisation (also quantising activations with calibration data) see the chapter's section 3.5.
