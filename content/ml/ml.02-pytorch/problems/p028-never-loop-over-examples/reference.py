import torch


def batch_predict(model, X, batch_size=4096):
    model.eval()
    with torch.no_grad():
        return torch.cat([model(X[i:i + batch_size]).argmax(1) for i in range(0, len(X), batch_size)])
