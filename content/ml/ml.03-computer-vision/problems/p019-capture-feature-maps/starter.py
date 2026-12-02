import torch


def feature_maps(model, x, layer_name):
    """Output of the module called `layer_name` (a name from model.named_modules()) for input x."""
    with torch.no_grad():
        return model(x)                                 # TODO: a forward hook on the named module, removed in `finally`
