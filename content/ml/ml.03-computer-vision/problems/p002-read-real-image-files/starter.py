import numpy as np
import torch
from PIL import Image


def load_image(path, size):
    """Read any image file as a float32 (3, height, width) tensor in [0, 1]. size = (height, width)."""
    h, w = size
    return torch.zeros(3, h, w)                     # TODO: open, convert("RGB"), resize if needed, to a CHW tensor
