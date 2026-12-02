import torch


def feature_maps(model, x, layer_name):
    modules = dict(model.named_modules())
    if layer_name not in modules:
        valid = ", ".join(repr(n) for n in modules)
        raise KeyError(f"no layer named {layer_name!r}; valid names: {valid}")
    captured = []
    handle = modules[layer_name].register_forward_hook(lambda m, inputs, out: captured.append(out.detach()))
    try:
        with torch.no_grad():
            model(x)
    finally:
        handle.remove()
    return captured[0]
