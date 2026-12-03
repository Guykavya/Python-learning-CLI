from itertools import product


def expand_matrix(matrix, include=(), exclude=()):
    axes = dict(matrix)
    combos = [dict(zip(axes, values)) for values in product(*axes.values())]
    combos = [c for c in combos
              if not any(all(c.get(k) == v for k, v in e.items()) for e in exclude)]
    for entry in include:
        matched = False
        for combo in combos:
            if all(combo[k] == v for k, v in entry.items() if k in axes):
                combo.update(entry)
                matched = True
        if not matched:
            combos.append(dict(entry))
    return combos
