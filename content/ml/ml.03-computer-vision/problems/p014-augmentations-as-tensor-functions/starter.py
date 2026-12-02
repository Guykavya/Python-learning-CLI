import torch
import torch.nn.functional as F


def random_shift(x, gen, max_shift=1, fill=0.0):
    """Shift each image by up to max_shift pixels; new pixels are `fill`."""
    return x.clone()                                   # TODO


def random_hflip(x, gen, p=0.5):
    """Flip each image left-right with probability p."""
    return x.clone()                                   # TODO


def add_noise(x, gen, sigma=0.3):
    """Add Gaussian noise with std sigma."""
    return x.clone()                                   # TODO


def cutout(x, gen, size=2, fill=0.0):
    """Erase one random size x size square per image."""
    return x.clone()                                   # TODO


def compose(*fns):
    """Return run(x, gen) applying fns in order."""
    def run(x, gen):
        return x                                       # TODO
    return run
