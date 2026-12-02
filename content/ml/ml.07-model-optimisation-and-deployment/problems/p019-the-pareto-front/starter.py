from dataclasses import dataclass


@dataclass(frozen=True)
class Row:
    """One candidate: how big, how accurate, how fast."""
    name: str
    size_kb: float
    acc: float
    p50_ms: float
    p95_ms: float


def dominates(a, b, acc_tol=0.0):
    """a is at least as good as b on size, p50 latency and accuracy (within acc_tol), and strictly better on one."""
    raise NotImplementedError


def pareto_front(rows, acc_tol=0.0):
    """The rows that no other row dominates, in their original order."""
    raise NotImplementedError


def choose(rows, min_acc, max_p95_ms=None, max_size_kb=None):
    """Smallest file among the rows that meet every constraint; ties go to the lower p95. None if nothing qualifies."""
    raise NotImplementedError
