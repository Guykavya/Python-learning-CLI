import torch
import torch.nn.functional as F


def predict_proba(model, X, tta=False):
    """Mean softmax probabilities over the views [X] (+ [X.flip(3)] when tta). Eval mode, no gradients."""
    return F.softmax(model(X), dim=0)                 # TODO: eval mode, no_grad, the right dimension, the flipped view
