from torch import nn


def freeze_features(model):
    for p in model.features.parameters():
        p.requires_grad = False
    return model


def adapt(model, n_classes, freeze):
    model.head[-1] = nn.Linear(model.head[-1].in_features, n_classes)
    if freeze:
        freeze_features(model)
    return model


def train_mode(model, bn_fixed):
    model.train()
    if bn_fixed:
        for m in model.modules():
            if isinstance(m, nn.modules.batchnorm._BatchNorm):
                m.eval()
