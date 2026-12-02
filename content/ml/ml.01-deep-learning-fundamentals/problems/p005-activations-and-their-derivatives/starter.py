import numpy as np

# Every function: element-wise, any shape, returns a float array of the same shape.


def sigmoid(z):
    return np.zeros(np.shape(z))


def d_sigmoid(z):
    return np.zeros(np.shape(z))


def tanh(z):
    return np.zeros(np.shape(z))


def d_tanh(z):
    return np.zeros(np.shape(z))


def relu(z):
    return np.zeros(np.shape(z))


def d_relu(z):
    return np.zeros(np.shape(z))


def leaky_relu(z, alpha=0.01):
    return np.zeros(np.shape(z))


def d_leaky_relu(z, alpha=0.01):
    return np.zeros(np.shape(z))
