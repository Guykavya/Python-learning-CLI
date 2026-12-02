import math
from collections import deque

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse


class LatencyRecorder:
    def __init__(self, maxlen, buckets=(5, 10, 25, 50, 100, 250, 1000)):
        self.buckets = tuple(buckets)
        self.recent = deque(maxlen=maxlen)
        self.counts = [0] * len(self.buckets)        # first bucket that fits; made cumulative when printed
        self.count, self.total = 0, 0.0

    def record(self, ms):
        self.recent.append(ms)
        self.count += 1
        self.total += ms
        for i, bound in enumerate(self.buckets):
            if ms <= bound:
                self.counts[i] += 1
                break

    def percentile(self, q):
        if not self.recent:
            return None
        values = sorted(self.recent)
        rank = max(1, math.ceil(q * len(values) / 100))
        return values[rank - 1]

    def metrics_text(self):
        lines = ["# TYPE churn_request_latency_ms histogram"]
        cumulative = 0
        for bound, c in zip(self.buckets, self.counts):
            cumulative += c
            lines.append(f'churn_request_latency_ms_bucket{{le="{bound}"}} {cumulative}')
        lines.append(f'churn_request_latency_ms_bucket{{le="+Inf"}} {self.count}')
        lines.append(f"churn_request_latency_ms_sum {self.total:.3f}")
        lines.append(f"churn_request_latency_ms_count {self.count}")
        return "\n".join(lines) + "\n"


def make_metrics_app(recorder):
    app = FastAPI()

    @app.get("/metrics", response_class=PlainTextResponse)
    def metrics():
        return recorder.metrics_text()

    return app
