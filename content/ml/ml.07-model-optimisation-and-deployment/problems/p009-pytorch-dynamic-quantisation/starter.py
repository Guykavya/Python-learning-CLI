import torch
from torch import nn
from torch.ao.quantization import quantize_dynamic


def quantise_model(model):
    """A new model whose Linear layers use dynamic int8 quantisation. The original model is not changed."""
    raise NotImplementedError
