import numpy as np
import pandas as pd


def ice(model, X, feature, grid):
    return np.zeros((len(X), len(grid)))


def partial_dependence_manual(model, X, feature, grid):
    return np.zeros(len(grid))
