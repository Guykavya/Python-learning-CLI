from statsmodels.tsa.arima.model import ARIMA


def best_order(y, candidates):
    if not candidates:
        raise ValueError("no candidate orders")
    if len({d for _, d, _ in candidates}) != 1:
        raise ValueError("AIC is only comparable between models with the same differencing d")
    aics = {tuple(o): float(ARIMA(y, order=tuple(o), trend="n").fit().aic) for o in candidates}
    best = min(aics, key=aics.get)
    return best, aics
