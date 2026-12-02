from statsmodels.tsa.arima.model import ARIMA


def best_order(y, candidates):
    return candidates[0], {}
