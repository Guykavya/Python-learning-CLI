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
    no_worse = a.size_kb <= b.size_kb and a.p50_ms <= b.p50_ms and a.acc >= b.acc - acc_tol
    better = a.size_kb < b.size_kb or a.p50_ms < b.p50_ms or a.acc > b.acc + acc_tol
    return no_worse and better


def pareto_front(rows, acc_tol=0.0):
    """The rows that no other row dominates, in their original order."""
    return [r for r in rows if not any(dominates(o, r, acc_tol) for o in rows if o is not r)]


def choose(rows, min_acc, max_p95_ms=None, max_size_kb=None):
    """Smallest file among the rows that meet every constraint; ties go to the lower p95. None if nothing qualifies."""
    ok = [r for r in rows if r.acc >= min_acc
          and (max_p95_ms is None or r.p95_ms <= max_p95_ms)
          and (max_size_kb is None or r.size_kb <= max_size_kb)]
    return min(ok, key=lambda r: (r.size_kb, r.p95_ms)) if ok else None
