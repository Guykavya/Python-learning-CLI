from contextlib import contextmanager
from dataclasses import dataclass


@dataclass
class Span:
    name: str
    depth: int
    start: float                 # seconds since the trace started
    end: float = 0.0             # seconds since the trace started (set when the block ends)
    error: bool = False

    @property
    def duration(self):
        return self.end - self.start


class Trace:
    def __init__(self, clock):
        self.clock = clock
        self.t0 = clock.time()
        self.spans = []          # every span, in the order they started
        self._open = []

    @contextmanager
    def span(self, name):
        s = Span(name, len(self._open), self.clock.time() - self.t0)
        self.spans.append(s)
        self._open.append(s)
        try:
            yield s
        except BaseException:
            s.error = True
            raise
        finally:
            s.end = self.clock.time() - self.t0
            self._open.pop()

    @property
    def total(self):
        return self.clock.time() - self.t0

    def waterfall(self):
        rows = []
        for s in self.spans:
            row = "  " * s.depth + s.name + f"  +{s.start * 1000:.0f}ms  {s.duration * 1000:.0f}ms"
            rows.append(row + ("  ERROR" if s.error else ""))
        return "\n".join(rows)
