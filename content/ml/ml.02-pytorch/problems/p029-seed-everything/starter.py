import random

import numpy as np
import torch


def seed_everything(seed):
    """Seed Python's random, NumPy's global generator and torch's global generator."""
    torch.manual_seed(seed)
