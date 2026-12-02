import math
from collections import deque

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse


class LatencyRecorder:
    def __init__(self, maxlen, buckets=(5, 10, 25, 50, 100, 250, 1000)):
        self.buckets = tuple(buckets)

    def record(self, ms):
        pass

    def percentile(self, q):
        return None

    def metrics_text(self):
        return ""


def make_metrics_app(recorder):
    app = FastAPI()
    return app
