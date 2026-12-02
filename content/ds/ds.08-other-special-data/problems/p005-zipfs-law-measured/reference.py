import re
from collections import Counter

import numpy as np

_PATTERN = re.compile(r"(?u)\b\w\w+\b")


def zipf_slope(docs, top=200):
    counts = Counter(t for d in docs for t in _PATTERN.findall(d.lower()))
    freq = np.array(sorted(counts.values(), reverse=True)[:top], dtype=float)
    rank = np.arange(1, len(freq) + 1)
    return float(np.polyfit(np.log(rank), np.log(freq), 1)[0])
