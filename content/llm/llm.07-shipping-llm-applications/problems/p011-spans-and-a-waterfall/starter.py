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

    def span(self, name):
        """A context manager: `with trace.span("llm") as s:` ... See problem.md for the rules."""
        raise NotImplementedError

    @property
    def total(self):
        raise NotImplementedError

    def waterfall(self):
        raise NotImplementedError
