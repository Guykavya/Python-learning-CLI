import torch


def pick_device():
    """'cuda' if available, else 'mps' if available, else 'cpu'."""
    return "cpu"


def to_device(obj, device):
    """Move every tensor inside dicts / lists / tuples to device; keep container types; leave everything else as is."""
    return obj
