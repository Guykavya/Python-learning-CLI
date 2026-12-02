def stages_to_run(stages, current_hashes, lock):
    """Names of the stages that must rerun, in a valid order. ValueError on a cycle."""
    names = list(stages)
    producer = {}
    for name, st in stages.items():
        for out in st["outs"]:
            producer[out] = name
    upstream = {n: {producer[d] for d in stages[n]["deps"] if d in producer} for n in names}

    order, placed = [], set()
    while len(order) < len(names):
        ready = [n for n in names if n not in placed and upstream[n] <= placed]
        if not ready:
            stuck = [n for n in names if n not in placed]
            on_cycle = [n for n in stuck if _reaches(n, n, upstream)]
            raise ValueError(f"cycle between stages: {', '.join(on_cycle)}")
        order.append(ready[0])
        placed.add(ready[0])

    stale = set()
    for n in order:
        files = list(stages[n]["deps"]) + list(stages[n]["outs"])
        if any(current_hashes.get(p) != lock.get(p) for p in files) or (upstream[n] & stale):
            stale.add(n)
    return [n for n in order if n in stale]


def _reaches(start, goal, upstream):
    seen, todo = set(), list(upstream[start])
    while todo:
        n = todo.pop()
        if n == goal:
            return True
        if n not in seen:
            seen.add(n)
            todo.extend(upstream[n])
    return False
