import numpy as np


def adam_first_step(w, g, lr, wd_decoupled=0.0, betas=(0.9, 0.999), eps=1e-8):
    w, g = np.asarray(w, float), np.asarray(g, float)
    b1, b2 = betas
    m = (1 - b1) * g                       # m and v start at zero
    v = (1 - b2) * g ** 2
    m_hat, v_hat = m / (1 - b1), v / (1 - b2)
    return w - lr * m_hat / (np.sqrt(v_hat) + eps) - lr * wd_decoupled * w


def adam_run(w0, grad_fn, lr, steps, l2=0.0, wd=0.0, betas=(0.9, 0.999), eps=1e-8):
    w = np.array(w0, dtype=float)
    b1, b2 = betas
    m, v = np.zeros_like(w), np.zeros_like(w)
    for t in range(1, steps + 1):
        g = grad_fn(w) + l2 * w            # L2 in the loss: its gradient joins the loss gradient
        m = b1 * m + (1 - b1) * g
        v = b2 * v + (1 - b2) * g ** 2
        m_hat, v_hat = m / (1 - b1 ** t), v / (1 - b2 ** t)
        w = w - lr * m_hat / (np.sqrt(v_hat) + eps) - lr * wd * w     # decoupled decay: outside the rescaling
    return w
