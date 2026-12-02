def n_params(sizes):
    return sum(a * b + b for a, b in zip(sizes[:-1], sizes[1:]))
