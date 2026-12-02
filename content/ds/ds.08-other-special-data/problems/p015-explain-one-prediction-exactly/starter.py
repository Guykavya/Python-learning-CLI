import numpy as np


def explain(pipe, text, k=5):
    return {"predicted": pipe.predict([text])[0], "score": 0.0, "intercept": 0.0, "contributions": {}, "top": []}
