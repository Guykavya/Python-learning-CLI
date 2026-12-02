BUCKETS = (0.1, 0.5, 1.0, 5.0)           # upper bounds in seconds; "+Inf" is always added


class Metrics:
    def __init__(self):
        self.counters = {}               # name -> {sorted label pairs -> value}
        self.samples = {}                # name -> {sorted label pairs -> [observed values]}

    def inc(self, name, labels=None, amount=1):
        raise NotImplementedError

    def observe(self, name, value, labels=None):
        raise NotImplementedError

    def render(self):
        raise NotImplementedError
