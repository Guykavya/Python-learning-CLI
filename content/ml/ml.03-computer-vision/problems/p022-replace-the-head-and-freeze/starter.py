from torch import nn


def freeze_features(model):
    """requires_grad = False on every parameter of model.features. Return the model."""
    return model                                        # TODO


def adapt(model, n_classes, freeze):
    """Replace model.head[-1] by a fresh Linear(in_features, n_classes); freeze the features if `freeze`."""
    return model                                        # TODO


def train_mode(model, bn_fixed):
    """model.train(); with bn_fixed, every batch-norm layer goes back to eval mode."""
    model.train()                                       # TODO: bn_fixed
