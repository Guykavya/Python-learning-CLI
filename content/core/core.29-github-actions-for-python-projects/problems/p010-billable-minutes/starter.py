import math  # noqa: F401


def billed_minutes(jobs, multipliers):
    """jobs: [(runner, seconds)]. Each job is rounded UP to whole minutes, then multiplied; return the int total."""
    # TODO: for every job: ceil(seconds / 60) * multipliers[runner]; negative seconds -> ValueError
    return None
