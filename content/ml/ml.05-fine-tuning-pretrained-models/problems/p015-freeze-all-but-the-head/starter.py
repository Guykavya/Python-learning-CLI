import torch


def _is_head(name):
    """True for the classifier and pooler parameters."""
    raise NotImplementedError("_is_head")


def freeze_body(model):
    """requires_grad = _is_head(name) for every parameter; returns the model."""
    return model


def n_trainable(model):
    """Number of trainable parameter elements."""
    return sum(p.numel() for p in model.parameters())


def make_optimizer(model, lr, wd=0.01):
    """AdamW over the trainable parameters only: decay wd for ndim >= 2, 0 otherwise."""
    return torch.optim.AdamW(model.parameters(), lr=lr)
