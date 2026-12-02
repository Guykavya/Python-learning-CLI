import torch


def _is_head(name):
    """True for the classifier and pooler parameters."""
    return "classifier" in name or "pooler" in name


def freeze_body(model):
    """requires_grad = _is_head(name) for every parameter; returns the model."""
    for n, p in model.named_parameters():
        p.requires_grad = _is_head(n)
    return model


def n_trainable(model):
    """Number of trainable parameter elements."""
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def make_optimizer(model, lr, wd=0.01):
    """AdamW over the trainable parameters only: decay wd for ndim >= 2, 0 otherwise."""
    named = [(n, p) for n, p in model.named_parameters() if p.requires_grad]
    return torch.optim.AdamW([{"params": [p for _, p in named if p.ndim >= 2], "weight_decay": wd},
                              {"params": [p for _, p in named if p.ndim < 2], "weight_decay": 0.0}], lr=lr)
