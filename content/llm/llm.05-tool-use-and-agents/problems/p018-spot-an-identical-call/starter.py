import json


def canonical(args):
    # TODO: stable text for the arguments
    return str(args)


class RepeatTracker:
    def __init__(self, max_repeats=3):
        self.max_repeats = max_repeats
        self.counts = {}

    def count(self, tool, args):
        return 0

    def record(self, tool, args):
        # TODO: count identical (tool, args) requests; True on the max_repeats-th one
        return False
