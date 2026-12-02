import numpy as np


def reason_codes(phi, names, texts, forbidden=(), k=3):
    phi = np.asarray(phi, dtype=float)
    out = []
    for i in np.argsort(-phi, kind="stable"):
        if phi[i] <= 0:
            break
        if names[i] in forbidden or names[i] not in texts:
            continue
        out.append((names[i], texts[names[i]], float(phi[i])))
        if len(out) == k:
            break
    return out
