BUCKETS = (0.1, 0.5, 1.0, 5.0)           # upper bounds in seconds; "+Inf" is always added


def _number(v):
    return str(int(v)) if v == int(v) else repr(v)


def _escape(value):
    return str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _labels(pairs):
    return "{" + ",".join(f'{k}="{_escape(v)}"' for k, v in pairs) + "}" if pairs else ""


def _key(labels):
    return tuple(sorted((str(k), str(v)) for k, v in (labels or {}).items()))


class Metrics:
    def __init__(self):
        self.counters = {}
        self.samples = {}

    def inc(self, name, labels=None, amount=1):
        if not name.endswith("_total"):
            raise ValueError(f"{name!r}: a counter name must end with _total")
        if amount < 0:
            raise ValueError("a counter never goes down")
        series = self.counters.setdefault(name, {})
        key = _key(labels)
        series[key] = series.get(key, 0) + amount

    def observe(self, name, value, labels=None):
        if name.endswith("_total"):
            raise ValueError(f"{name!r}: a histogram name must not end with _total")
        self.samples.setdefault(name, {}).setdefault(_key(labels), []).append(value)

    def render(self):
        lines = []
        for name in sorted(set(self.counters) | set(self.samples)):
            if name in self.counters:
                lines.append(f"# TYPE {name} counter")
                for key, value in sorted(self.counters[name].items()):
                    lines.append(f"{name}{_labels(key)} {_number(value)}")
            else:
                lines.append(f"# TYPE {name} histogram")
                for key, values in sorted(self.samples[name].items()):
                    for bound in BUCKETS:
                        lines.append(f"{name}_bucket{_labels(key + (('le', str(bound)),))} {sum(1 for v in values if v <= bound)}")
                    lines.append(f"{name}_bucket{_labels(key + (('le', '+Inf'),))} {len(values)}")
                    lines.append(f"{name}_sum{_labels(key)} {_number(sum(values))}")
                    lines.append(f"{name}_count{_labels(key)} {len(values)}")
        return "\n".join(lines) + "\n" if lines else ""
