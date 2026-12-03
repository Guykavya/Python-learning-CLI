def job_levels(jobs):
    remaining = {name: set(needs) for name, needs in jobs.items()}
    for name, needs in remaining.items():
        for other in sorted(needs):
            if other not in jobs:
                raise ValueError(f"job {name!r} needs unknown job {other!r}")
    levels, done = [], set()
    while remaining:
        ready = sorted(name for name, needs in remaining.items() if needs <= done)
        if not ready:
            raise ValueError("cycle between jobs: " + ", ".join(sorted(remaining)))
        levels.append(ready)
        done |= set(ready)
        for name in ready:
            del remaining[name]
    return levels
