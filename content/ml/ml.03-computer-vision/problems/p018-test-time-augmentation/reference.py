import torch
import torch.nn.functional as F


def predict_proba(model, X, tta=False):
    model.eval()
    with torch.no_grad():
        views = [X]
        if tta:
            views.append(X.flip(3))
        return torch.stack([F.softmax(model(v), dim=1) for v in views]).mean(0)
