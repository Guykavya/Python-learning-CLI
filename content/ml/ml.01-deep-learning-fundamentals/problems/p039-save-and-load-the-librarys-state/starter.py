import numpy as np


def save_state(net, path):
    """Save every array of every layer's state() with np.savez, keys "layer{i}_{j}"."""
    pass


def load_state(net, path):
    """Check every key and shape first (ValueError naming the layer), then copy the arrays IN PLACE."""
    pass
