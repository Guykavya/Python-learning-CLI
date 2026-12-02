import json


def canonical(args):
    """One text per set of arguments: sorted keys, no spaces, so key order cannot hide a repeat."""
    return json.dumps(args, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class RepeatTracker:
    def __init__(self, max_repeats=3):
        if max_repeats < 2:
            raise ValueError("max_repeats must be at least 2 (1 would stop every first call)")
        self.max_repeats = max_repeats
        self.counts = {}

    def key(self, tool, args):
        return tool + "|" + canonical(args)

    def count(self, tool, args):
        return self.counts.get(self.key(tool, args), 0)

    def record(self, tool, args):
        """Count one request. True means: this is the Nth identical request, stop the run before running it."""
        k = self.key(tool, args)
        self.counts[k] = self.counts.get(k, 0) + 1
        return self.counts[k] >= self.max_repeats
