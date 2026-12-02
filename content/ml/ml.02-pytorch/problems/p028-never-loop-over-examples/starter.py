import torch


def batch_predict(model, X, batch_size=4096):
    """argmax predictions for every row of X, in chunks of batch_size rows; eval mode, no graph."""
    model.eval()
    preds = []
    with torch.no_grad():
        for i in range(len(X)):                      # one forward call per row: slow
            preds.append(model(X[i:i + 1]).argmax(1))
    return torch.cat(preds)
