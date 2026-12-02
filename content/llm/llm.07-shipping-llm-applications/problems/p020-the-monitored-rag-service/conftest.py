"""conftest: the chapter's code (llm.07 sections 2.1 to 6.3), copied VERBATIM, one chapter file per string below.
vclock.py, ragsys.py, backend.py, resilience.py, cache.py, observability.py, rag.py, release.py are loaded as modules with those names, so `import backend` and `from vclock import VirtualClock` work exactly as in the chapter.
It is the test bench: your solution.py never imports this file; the tests pass what you need as arguments.
Nothing here calls a real provider or reads the real clock: every model call and every wait advances a VirtualClock."""
import sys
import types

_CHAPTER_FILES = [
    ('vclock', r'''"""vclock: virtual time. Everything that 'takes time' (a model call, a retry wait) advances this clock instead of really waiting,
so a test can serve a day of traffic in milliseconds and every latency is exactly reproducible."""
from __future__ import annotations

import threading


class VirtualClock:
    def __init__(self, start: float = 0.0):
        self._now, self._lock = start, threading.Lock()

    def time(self) -> float:
        with self._lock:
            return self._now

    def sleep(self, seconds: float) -> None:
        with self._lock:
            self._now += max(0.0, seconds)
'''),
    ('ragsys', r'''"""ragsys: the llm.03 question-answering system in miniature, with knobs, so we can EVALUATE changes to it.

Pipeline: chunk -> keyword index (BM25) [+ LSA vectors, fused with RRF] -> optional rerank -> top-k sources ->
extractive answer, or a refusal if the best sentence covers too little of the question."""
from __future__ import annotations

import math
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace

import numpy as np

STOP = frozenset("a an the and or but if of to in on at by for with from as is are was were be been it its this that these those i you we they my your our me do does did can could will would should may might have has had not no what which who how any there here".split())


def stem(w):
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def tokenize(text):
    return [stem(w) for w in re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower()) if w not in STOP]


QUESTION_WORDS = frozenset({"much", "many", "long", "often", "old", "big", "come", "get", "make", "need", "take", "buy", "hour", "day", "pay", "size", "match"})


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$-])", text.strip()) if s.strip()]


@dataclass(frozen=True)
class Config:
    chunking: str = "section"          # "section" (one chunk per section) or "fixed" (blind cuts of `size` characters)
    size: int = 400
    with_title: bool = True            # add document title and heading to the INDEXED text
    retriever: str = "bm25+lsa"        # "bm25" or "bm25+lsa"
    rerank: bool = True
    top_k: int = 3                     # sources handed to the answerer
    min_coverage: float = 0.4          # refuse if the best sentence covers less of the question than this
    unknown_word_check: bool = False   # refuse if the question asks about a word that appears nowhere in the library


@dataclass
class Chunk:
    id: str
    doc_id: str
    text: str
    index_text: str
    title: str


@dataclass
class Result:
    answer: str
    refused: bool
    retrieved: list[str]                     # chunk ids of the sources, in order
    cited: list[str]                         # chunk ids the answer cites
    prompt_tokens: int
    latency_ms: float
    coverage: float = 0.0


def make_chunks(docs, cfg: Config) -> list[Chunk]:
    out = []
    for d in docs:
        pieces = []
        if cfg.chunking == "fixed":
            whole = " ".join(t for _, t in d["sections"])
            step = max(1, cfg.size - cfg.size // 4)
            pieces = [("", whole[i:i + cfg.size].strip()) for i in range(0, len(whole), step) if whole[i:i + cfg.size].strip()]
        else:
            pieces = list(d["sections"])
        for i, (heading, text) in enumerate(pieces):
            out.append(Chunk(f"{d['id']}:{i}", d["id"], text, f"{d['title']}. {heading}. {text}" if cfg.with_title else text, d["title"]))
    return out


class BM25:
    def __init__(self, texts, k1=1.5, b=0.75):
        self.k1, self.b, self.docs = k1, b, [tokenize(t) for t in texts]
        self.avg = sum(len(d) for d in self.docs) / max(1, len(self.docs))
        self.post = defaultdict(list)
        for i, d in enumerate(self.docs):
            for w, c in Counter(d).items():
                self.post[w].append((i, c))
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - len(p) + 0.5) / (len(p) + 0.5)) for w, p in self.post.items()}

    def rank(self, q, k):
        s = [0.0] * len(self.docs)
        for w in set(tokenize(q)):
            for i, tf in self.post.get(w, ()):
                s[i] += self.idf[w] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * len(self.docs[i]) / self.avg))
        return [i for i in sorted(range(len(s)), key=lambda i: -s[i])[:k] if s[i] > 0]


class LSA:
    def __init__(self, texts, dim=32):
        docs = [Counter(tokenize(t)) for t in texts]
        words = sorted(set().union(*[set(d) for d in docs]))
        self.vocab = {w: i for i, w in enumerate(words)}
        df = np.array([sum(w in d for d in docs) for w in words])
        self.idf = np.log((1 + len(texts)) / (1 + df)) + 1
        self.matrix = self._tfidf(docs)
        _, _, vt = np.linalg.svd(self.matrix, full_matrices=False)
        self.comp = vt[:dim]
        self.vecs = self._norm(self.matrix @ self.comp.T)

    def _tfidf(self, counters):
        m = np.zeros((len(counters), len(self.vocab)))
        for r, c in enumerate(counters):
            for w, n in c.items():
                if w in self.vocab:
                    m[r, self.vocab[w]] = (1 + math.log(n)) * self.idf[self.vocab[w]]
        return m

    @staticmethod
    def _norm(m):
        n = np.linalg.norm(m, axis=-1, keepdims=True)
        return m / np.where(n == 0, 1, n)

    def rank(self, q, k):
        qv = self._norm(self._tfidf([Counter(tokenize(q))]) @ self.comp.T)[0]
        return [int(i) for i in np.argsort(-(self.vecs @ qv))[:k]]


def rrf(rankings, k=60):
    s = {}
    for r in rankings:
        for pos, item in enumerate(r, start=1):
            s[item] = s.get(item, 0.0) + 1 / (k + pos)
    return [i for i, _ in sorted(s.items(), key=lambda p: -p[1])]


def rerank_score(q, text, title):
    qt, tt = tokenize(q), set(tokenize(text)) | set(tokenize(title))
    if not qt:
        return 0.0
    qs = set(qt)
    cov = sum(w in tt for w in qs) / len(qs)
    nums = {w for w in qs if w.lstrip("-")[:1].isdigit()}
    num = len(nums & tt) / len(nums) if nums else 0.0
    ttl = len(qs & set(tokenize(title))) / len(qs)
    return cov + 0.4 * ttl + 0.3 * num


class RagSystem:
    def __init__(self, docs, cfg: Config = Config()):
        self.cfg = cfg
        self.chunks = make_chunks(docs, cfg)
        texts = [c.index_text for c in self.chunks]
        self.vocab = {w for t in texts for w in tokenize(t)}
        self.bm25 = BM25(texts)
        self.lsa = LSA(texts) if cfg.retriever == "bm25+lsa" else None

    def retrieve(self, question, pool=20):
        lists = [self.bm25.rank(question, pool)]
        if self.lsa is not None:
            lists.append(self.lsa.rank(question, pool))
        order = rrf(lists)[:pool] if len(lists) > 1 else lists[0]
        if self.cfg.rerank:
            order = sorted(order[:10], key=lambda i: -rerank_score(question, self.chunks[i].text, self.chunks[i].title))
        return order[: self.cfg.top_k]

    def answer(self, question) -> Result:
        t0 = time.perf_counter()
        order = self.retrieve(question)
        src = [self.chunks[i] for i in order]
        q = set(tokenize(question))
        best = (0.0, None, "")
        for c in src:
            for s in sentences(c.text):
                cov = len(q & set(tokenize(s))) / len(q) if q else 0.0
                if cov > best[0]:
                    best = (cov, c.id, s)
        refused = best[1] is None or best[0] < self.cfg.min_coverage
        if self.cfg.unknown_word_check and not refused:
            unknown = [w for w in q if w not in self.vocab and w not in QUESTION_WORDS]
            refused = bool(unknown)                                   # "colour", "red", "vegan": the library never uses these words
        prompt_tokens = math.ceil((sum(len(c.text) for c in src) + len(question) + 400) / 4)        # sources + question + instructions
        return Result("" if refused else best[2], refused, [c.id for c in src], [] if refused else [best[1]], prompt_tokens,
                      (time.perf_counter() - t0) * 1e3, best[0])
'''),
    ('backend', r'''"""backend: pretend model providers. A backend takes a prompt and returns text, token usage, and how long it 'took' (virtual time).
Each model version has a price, a speed and a BEHAVIOUR, so we can practise changing models without any real provider."""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass

from ragsys import sentences, tokenize


@dataclass(frozen=True)
class ModelSpec:
    name: str                 # e.g. "kestrel-chat"
    version: str              # e.g. "2025-03-01". ALWAYS pin an exact version.
    price_in_per_m: float     # dollars per million input tokens (illustrative)
    price_out_per_m: float
    ttft_s: float             # time to first token
    tokens_per_s: float
    behaviour: str = "v1"     # how the fake model answers: v1, v2 or v3bad

    @property
    def id(self) -> str:
        return f"{self.name}@{self.version}"


class BackendError(Exception):
    def __init__(self, message: str, status: int = 500, retryable: bool = True):
        super().__init__(message)
        self.status, self.retryable = status, retryable


class BackendTimeout(BackendError):
    def __init__(self, message: str = "the provider did not answer in time"):
        super().__init__(message, 504, True)


@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    latency_s: float
    model_id: str
    cost: float


def tokens_of(text: str) -> int:
    return math.ceil(len(text) / 4) if text else 0


REFUSAL = "I could not find that in the documents."


def _answer(spec: ModelSpec, user: str) -> str:
    """Answer from the <source n="..."> blocks of the prompt, extractively. The behaviour differs by model version."""
    question = user.rsplit("Question:", 1)[-1]
    q = set(tokenize(question))
    best = (0.0, 0, "")
    for m in re.finditer(r'<source n="(\d+)"[^>]*>\n(.*?)\n</source>', user, re.DOTALL):
        for sentence in sentences(m.group(2)):
            coverage = len(q & set(tokenize(sentence))) / len(q) if q else 0.0
            if coverage > best[0]:
                best = (coverage, int(m.group(1)), sentence.strip())
    need = {"v3bad": 0.6, "mini": 0.5}.get(spec.behaviour, 0.4)           # v3bad and mini refuse more: that is how a regression or a cheaper model looks
    if best[0] < need:
        return REFUSAL
    digest = int(hashlib.sha256((spec.id + question).encode()).hexdigest(), 16) % 100
    cite = "" if (spec.behaviour == "v3bad" and digest < 35) else f" [{best[1]}]"      # v3bad also forgets to cite
    if spec.behaviour == "v2":
        return f"Based on the documents, {best[2]}{cite} Let me know if you need anything else."
    return f"{best[2]}{cite}"


class FakeBackend:
    """A model endpoint. `slow_factor` multiplies latency (a provider slowdown); `fail_next` makes the next N calls fail; `down` fails every call."""

    def __init__(self, spec: ModelSpec, clock):
        self.spec, self.clock = spec, clock
        self.slow_factor, self.fail_next, self.down, self.calls = 1.0, 0, False, 0

    def complete(self, system: str, user: str, max_tokens: int = 300, timeout: float | None = None) -> Completion:
        self.calls += 1
        if self.down:
            self.clock.sleep(0.05)
            raise BackendError("provider unavailable (503)", 503)
        if self.fail_next > 0:
            self.fail_next -= 1
            self.clock.sleep(0.05)
            raise BackendError("temporary provider error (500)", 500)
        text = _answer(self.spec, user)
        n_in, n_out = tokens_of(system) + tokens_of(user), min(tokens_of(text), max_tokens)
        latency = (self.spec.ttft_s + n_out / self.spec.tokens_per_s) * self.slow_factor
        if timeout is not None and latency > timeout:
            self.clock.sleep(timeout)                          # we waited the whole timeout and gave up (the provider may still bill for it)
            raise BackendTimeout()
        self.clock.sleep(latency)
        cost = (n_in * self.spec.price_in_per_m + n_out * self.spec.price_out_per_m) / 1e6
        return Completion(text, n_in, n_out, latency, self.spec.id, cost)
'''),
    ('resilience', r'''"""resilience: retries with backoff, a circuit breaker, and a fallback model, around any backend (llm.02, in miniature)."""
from __future__ import annotations

import random

from backend import BackendError


class ReliableBackend:
    def __init__(self, primary, fallback, clock, *, max_attempts: int = 2, base_delay: float = 0.2, failure_threshold: int = 3, reset_after_s: float = 30.0,
                 rng: random.Random | None = None):
        self.primary, self.fallback, self.clock = primary, fallback, clock
        self.max_attempts, self.base_delay = max_attempts, base_delay
        self.threshold, self.reset_after = failure_threshold, reset_after_s
        self.rng = rng or random.Random(0)
        self.failures, self.opened_at = 0, None
        self.used_fallback = False

    @property
    def breaker_state(self) -> str:
        if self.opened_at is None:
            return "closed"
        return "half-open" if self.clock.time() - self.opened_at >= self.reset_after else "open"

    def complete(self, system: str, user: str, max_tokens: int = 300, timeout: float | None = None):
        """Returns a Completion. Sets .used_fallback so the caller can record that the primary was not used."""
        self.used_fallback = False
        if self.breaker_state != "open":
            for attempt in range(1, self.max_attempts + 1):
                try:
                    result = self.primary.complete(system, user, max_tokens, timeout)
                    self.failures, self.opened_at = 0, None
                    return result
                except BackendError as exc:
                    self.failures += 1
                    if self.failures >= self.threshold or self.breaker_state == "half-open":
                        self.opened_at = self.clock.time()
                    if not exc.retryable or attempt == self.max_attempts or self.breaker_state == "open":
                        break
                    self.clock.sleep(self.rng.uniform(0, self.base_delay * 2 ** (attempt - 1)))
        if self.fallback is None:
            raise BackendError("no provider available", 503)
        self.used_fallback = True
        return self.fallback.complete(system, user, max_tokens, timeout)
'''),
    ('cache', r'''"""cache: reuse an answer instead of paying for it again. The hard part is deciding when an old answer is still the right answer."""
from __future__ import annotations

import re
import threading
from collections import OrderedDict


def normalise_question(q: str) -> str:
    return " ".join(re.findall(r"[a-z0-9$.\-]+", q.lower()))


def cache_key(question: str, *, scope: str, model_id: str, prompt_version: str, index_version: str) -> str:
    """Everything that can change the answer is part of the key. Change any of them and the old entry is simply never found."""
    return "|".join([scope, model_id, prompt_version, index_version, normalise_question(question)])


class ResponseCache:
    def __init__(self, clock, ttl_s: float = 3600.0, max_items: int = 1000):
        self.clock, self.ttl_s, self.max_items = clock, ttl_s, max_items
        self._data: OrderedDict[str, tuple[float, object]] = OrderedDict()
        self._lock = threading.Lock()
        self._key_locks: dict[str, threading.Lock] = {}
        self.hits = self.misses = self.evictions = 0

    def get(self, key: str):
        with self._lock:
            item = self._data.get(key)
            if item is None or self.clock.time() - item[0] > self.ttl_s:
                self._data.pop(key, None)
                self.misses += 1
                return None
            self._data.move_to_end(key)                       # most recently used
            self.hits += 1
            return item[1]

    def put(self, key: str, value) -> None:
        with self._lock:
            self._data[key] = (self.clock.time(), value)
            self._data.move_to_end(key)
            while len(self._data) > self.max_items:
                self._data.popitem(last=False)                # evict the least recently used
                self.evictions += 1

    def get_or_compute(self, key: str, compute):
        """Single-flight: if many requests miss the SAME key at once, only one computes; the others wait and share its result."""
        value = self.get(key)
        if value is not None:
            return value, True
        with self._lock:
            lock = self._key_locks.setdefault(key, threading.Lock())
        with lock:
            with self._lock:
                item = self._data.get(key)
                fresh = item is not None and self.clock.time() - item[0] <= self.ttl_s
            if fresh:
                with self._lock:
                    self.hits += 1
                return item[1], True
            value = compute()
            self.put(key, value)
            return value, False

    def clear(self) -> None:
        with self._lock:
            self._data.clear()

    def __len__(self) -> int:
        return len(self._data)

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total else 0.0
'''),
    ('observability', r'''"""observability: logs say WHAT happened, metrics say HOW OFTEN and HOW SLOW, traces say WHERE the time went. All three, per request."""
from __future__ import annotations

import json
import math
import re
from collections import defaultdict
from dataclasses import dataclass, field

BUCKETS = (0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)


def percentile(values: list[float], p: float) -> float:
    """Nearest-rank percentile: the smallest value that at least p percent of the values do not exceed."""
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]


class Metrics:
    """Counters, gauges and histograms with labels, plus text exposition in the Prometheus format."""

    def __init__(self):
        self.counters: dict[tuple, float] = defaultdict(float)
        self.gauges: dict[tuple, float] = {}
        self.samples: dict[tuple, list[float]] = defaultdict(list)

    @staticmethod
    def _key(name: str, labels: dict | None):
        return (name, tuple(sorted((labels or {}).items())))

    def inc(self, name: str, amount: float = 1.0, **labels) -> None:
        self.counters[self._key(name, labels)] += amount

    def set(self, name: str, value: float, **labels) -> None:
        self.gauges[self._key(name, labels)] = value

    def observe(self, name: str, value: float, **labels) -> None:
        self.samples[self._key(name, labels)].append(value)

    def counter(self, name: str, **labels) -> float:
        return self.counters.get(self._key(name, labels), 0.0)

    def values(self, name: str, **labels) -> list[float]:
        return self.samples.get(self._key(name, labels), [])

    def render(self) -> str:
        lines = []
        fmt = lambda labels: "{" + ",".join(f'{k}="{v}"' for k, v in labels) + "}" if labels else ""
        for (name, labels), v in sorted(self.counters.items()):
            lines.append(f"{name}{fmt(labels)} {v:g}")
        for (name, labels), v in sorted(self.gauges.items()):
            lines.append(f"{name}{fmt(labels)} {v:g}")
        for (name, labels), vals in sorted(self.samples.items()):
            for b in BUCKETS:
                lines.append(f'{name}_bucket{fmt(labels + (("le", str(b)),))} {sum(1 for x in vals if x <= b)}')
            lines.append(f'{name}_bucket{fmt(labels + (("le", "+Inf"),))} {len(vals)}')
            lines.append(f"{name}_count{fmt(labels)} {len(vals)}")
            lines.append(f"{name}_sum{fmt(labels)} {sum(vals):g}")
        return "\n".join(lines) + "\n"


@dataclass
class Span:
    name: str
    start: float
    end: float = 0.0

    @property
    def duration(self) -> float:
        return self.end - self.start


class Trace:
    """The spans of one request. `with trace.span("llm"):` times a step using the (virtual) clock."""

    def __init__(self, clock, request_id: str):
        self.clock, self.request_id, self.spans = clock, request_id, []
        self.started = clock.time()

    def span(self, name: str):
        trace = self

        class _Span:
            def __enter__(self_):
                self_.s = Span(name, trace.clock.time())
                trace.spans.append(self_.s)
                return self_.s

            def __exit__(self_, *exc):
                self_.s.end = trace.clock.time()
                return False
        return _Span()

    @property
    def total(self) -> float:
        return self.clock.time() - self.started

    def waterfall(self, width: int = 40) -> str:
        total = max(self.total, 1e-9)
        rows = []
        for s in self.spans:
            lead = int((s.start - self.started) / total * width)
            bar = max(1, round(s.duration / total * width))
            rows.append(f"  {s.name:<10}{' ' * lead}{'#' * bar}  {s.duration * 1000:7.1f} ms")
        return "\n".join(rows)


EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def redact(text: str) -> str:
    return EMAIL.sub("[email]", text)


class JsonLogger:
    """One JSON object per line, personal data redacted, kept in memory (a real one would write to stdout or a file)."""

    def __init__(self):
        self.lines: list[str] = []

    def log(self, event: str, **fields) -> None:
        self.lines.append(redact(json.dumps({"event": event, **fields}, default=str)))

    def records(self) -> list[dict]:
        return [json.loads(l) for l in self.lines]


@dataclass
class RequestRecord:
    t: float
    ok: bool
    latency_s: float
    cost: float
    model_id: str
    cache_hit: bool
    refused: bool = False
    cited: bool = True
    fallback: bool = False


@dataclass(frozen=True)
class AlertRule:
    name: str
    metric: str                 # "p95_latency_s", "error_rate", "cost_per_1k", "citation_rate", "refusal_rate"
    op: str                     # ">" or "<"
    threshold: float
    min_requests: int = 20      # do not alert on a handful of requests


def window_stats(records: list[RequestRecord]) -> dict:
    n = len(records)
    if not n:
        return {"n": 0}
    answered = [r for r in records if r.ok]
    return {"n": n, "error_rate": 1 - len(answered) / n, "p50_latency_s": percentile([r.latency_s for r in records], 50),
            "p95_latency_s": percentile([r.latency_s for r in records], 95), "p99_latency_s": percentile([r.latency_s for r in records], 99),
            "cost_per_1k": sum(r.cost for r in records) / n * 1000, "cache_hit_rate": sum(r.cache_hit for r in records) / n,
            "citation_rate": (sum(r.cited for r in answered if not r.refused) / max(1, sum(1 for r in answered if not r.refused))),
            "refusal_rate": sum(r.refused for r in answered) / max(1, len(answered)), "fallback_rate": sum(r.fallback for r in records) / n}


def evaluate_alerts(records: list[RequestRecord], rules: list[AlertRule]) -> list[str]:
    stats = window_stats(records)
    fired = []
    for r in rules:
        if stats["n"] < r.min_requests:
            continue
        value = stats[r.metric]
        if (r.op == ">" and value > r.threshold) or (r.op == "<" and value < r.threshold):
            fired.append(f"{r.name}: {r.metric} = {value:.3f} {r.op} {r.threshold}")
    return fired
'''),
    ('rag', r'''"""rag: the request pipeline. cache -> retrieve -> prompt -> model -> validate, with a trace span around every step."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

from backend import REFUSAL, BackendError, BackendTimeout
from cache import ResponseCache, cache_key
from observability import JsonLogger, Metrics, RequestRecord, Trace
from ragsys import RagSystem

SYSTEM = ("You answer questions using ONLY the sources. Cite the source number in square brackets, like [1]. "
          "If the sources do not contain the answer, say that you could not find it.")


class ServiceError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status, self.code = status, code


@dataclass(frozen=True)
class ServiceConfig:
    prompt_version: str = "p1"
    index_version: str = "idx-1"
    top_k: int = 3
    max_tokens: int = 300
    llm_timeout_s: float = 5.0
    retrieve_s: float = 0.004            # simulated retrieval time
    cache_hit_s: float = 0.002


def build_prompt(question: str, sources: list[dict]) -> str:
    blocks = [f'<source n="{s["n"]}" title="{s["title"]}">\n{s["text"].replace("</source>", "[/source]")}\n</source>' for s in sources]
    return "\n\n".join(blocks) + f"\n\nQuestion: {question}"


def parse_answer(text: str, sources: list[dict]) -> dict:
    refused = text.strip() == REFUSAL
    cited_numbers = [int(n) for n in re.findall(r"\[(\d+)\]", text)]
    valid = [n for n in cited_numbers if 1 <= n <= len(sources)]
    return {"refused": refused, "cited": bool(valid) or refused, "citations": sorted(set(valid))}


class Pipeline:
    def __init__(self, rag: RagSystem, backend_for, clock, metrics: Metrics, logger: JsonLogger, cache: ResponseCache | None, config: ServiceConfig = ServiceConfig()):
        """backend_for(user_id) -> (object with .complete(...), model id that WILL serve this user). The id is part of the cache key."""
        self.rag, self.backend_for, self.clock = rag, backend_for, clock
        self.metrics, self.logger, self.cache, self.cfg = metrics, logger, cache, config
        self.records: list[RequestRecord] = []

    def _answer(self, user_id: str, question: str, trace: Trace) -> dict:
        backend, model_id = self.backend_for(user_id)
        with trace.span("retrieve"):
            self.clock.sleep(self.cfg.retrieve_s)
            order = self.rag.retrieve(question)
            sources = [{"n": i, "title": self.rag.chunks[c].title, "text": self.rag.chunks[c].text, "id": self.rag.chunks[c].id} for i, c in enumerate(order[: self.cfg.top_k], 1)]
        with trace.span("prompt"):
            prompt = build_prompt(question, sources)
        with trace.span("llm"):
            completion = backend.complete(SYSTEM, prompt, self.cfg.max_tokens, self.cfg.llm_timeout_s)
        with trace.span("validate"):
            parsed = parse_answer(completion.text, sources)
        return {"text": completion.text, "sources": [{"n": s["n"], "title": s["title"], "id": s["id"]} for s in sources], "parsed": parsed,
                "model_id": completion.model_id, "input_tokens": completion.input_tokens, "output_tokens": completion.output_tokens, "cost": completion.cost,
                "fallback": getattr(backend, "used_fallback", False)}

    def ask(self, user_id: str, question: str, request_id: str) -> dict:
        trace = Trace(self.clock, request_id)
        m, cfg = self.metrics, self.cfg
        _, model_id = self.backend_for(user_id)
        key = cache_key(question, scope="public", model_id=model_id, prompt_version=cfg.prompt_version, index_version=cfg.index_version)
        cache_hit, result = False, None
        try:
            if self.cache is not None:
                with trace.span("cache"):
                    result = self.cache.get(key)
                    if result is not None:
                        self.clock.sleep(cfg.cache_hit_s)
                        cache_hit = True
            if result is None:
                result = self._answer(user_id, question, trace)
                if self.cache is not None and not result["fallback"]:
                    self.cache.put(key, result)                    # never cache an answer from the fallback model under the primary's key
        except BackendError as exc:
            status = 504 if isinstance(exc, BackendTimeout) else 503
            m.inc("requests_total", status=str(status))
            m.observe("request_latency_seconds", trace.total)
            self.records.append(RequestRecord(self.clock.time(), False, trace.total, 0.0, model_id, False))
            self.logger.log("request_failed", request_id=request_id, status=status, error=str(exc), latency_s=round(trace.total, 4))
            raise ServiceError(status, "timeout" if status == 504 else "provider_unavailable", "the language model is not available right now") from None
        cost = 0.0 if cache_hit else result["cost"]
        latency = trace.total
        p = result["parsed"]
        m.inc("requests_total", status="200")
        m.inc("cache_total", result="hit" if cache_hit else "miss")
        m.observe("request_latency_seconds", latency)
        if not cache_hit:
            m.inc("tokens_total", result["input_tokens"], kind="input", model=result["model_id"])
            m.inc("tokens_total", result["output_tokens"], kind="output", model=result["model_id"])
            m.inc("cost_dollars_total", cost, model=result["model_id"])
            if result["fallback"]:
                m.inc("fallback_total")
        if not p["cited"]:
            m.inc("answers_without_citation_total", model=result["model_id"])
        if p["refused"]:
            m.inc("refusals_total", model=result["model_id"])
        self.records.append(RequestRecord(self.clock.time(), True, latency, cost, result["model_id"], cache_hit, p["refused"], p["cited"], result["fallback"]))
        self.logger.log("request", request_id=request_id, user=hashlib.sha256(user_id.encode()).hexdigest()[:8], model=result["model_id"], cache_hit=cache_hit,
                        latency_ms=round(latency * 1000, 1), cost_usd=round(cost, 8), tokens_in=0 if cache_hit else result["input_tokens"],
                        tokens_out=0 if cache_hit else result["output_tokens"], refused=p["refused"], cited=p["cited"],
                        spans={s.name: round(s.duration * 1000, 1) for s in trace.spans})
        return {"request_id": request_id, "answer": result["text"], "refused": p["refused"], "citations": [s for s in result["sources"] if s["n"] in p["citations"]],
                "model": result["model_id"], "cache_hit": cache_hit, "latency_ms": round(latency * 1000, 1), "cost_usd": round(cost, 8),
                "tokens": {"input": 0 if cache_hit else result["input_tokens"], "output": 0 if cache_hit else result["output_tokens"]}, "trace": trace}
'''),
    ('release', r'''"""release: changing the model (or the provider) without breaking the service. Pin versions, compare before switching, roll out gradually,
and keep a way back."""
from __future__ import annotations

import hashlib
import math
import tomllib
from dataclasses import dataclass

from backend import FakeBackend, ModelSpec, REFUSAL


def load_registry(path) -> dict[str, ModelSpec]:
    """models.toml: one [models."name@version"] table per model. A model without an exact version is refused ('latest' is not a version)."""
    with open(path, "rb") as f:
        data = tomllib.load(f)
    registry = {}
    for model_id, row in data["models"].items():
        name, _, version = model_id.partition("@")
        if not version or version.lower() in ("latest", "stable", "default"):
            raise ValueError(f"{model_id!r}: pin an exact version, not an alias")
        registry[model_id] = ModelSpec(name, version, float(row["price_in_per_m"]), float(row["price_out_per_m"]), float(row["ttft_s"]),
                                       float(row["tokens_per_s"]), row.get("behaviour", "v1"))
    return registry


def sticky_bucket(user_id: str, salt: str = "canary") -> int:
    """0..99, the same for the same user every time, so a user does not flip between model versions from one request to the next."""
    return int(hashlib.sha256((salt + user_id).encode()).hexdigest(), 16) % 100


class ModelRouter:
    """Chooses the model version for each user: the stable one, or the canary for a sticky `percent` of users."""

    def __init__(self, backends: dict[str, FakeBackend], stable: str, clock, fallback: str | None = None):
        self.backends, self.stable, self.clock = backends, stable, clock
        self.canary: str | None = None
        self.percent = 0
        self.fallback_id = fallback
        self._reliable: dict[str, ReliableBackend] = {}

    def _wrap(self, model_id: str):
        from resilience import ReliableBackend                      # imported here so this file can be read before resilience.py exists in the chapter
        if model_id not in self._reliable:
            fb = self.backends[self.fallback_id] if self.fallback_id and self.fallback_id != model_id else None
            self._reliable[model_id] = ReliableBackend(self.backends[model_id], fb, self.clock)
        return self._reliable[model_id]

    def model_for(self, user_id: str) -> str:
        if self.canary and sticky_bucket(user_id) < self.percent:
            return self.canary
        return self.stable

    def backend_for(self, user_id: str):
        mid = self.model_for(user_id)
        return self._wrap(mid), mid

    def start_canary(self, model_id: str, percent: int) -> None:
        if model_id not in self.backends:
            raise KeyError(model_id)
        self.canary, self.percent = model_id, percent

    def promote(self) -> None:
        if self.canary:
            self.stable, self.canary, self.percent = self.canary, None, 0

    def rollback(self) -> None:
        self.canary, self.percent = None, 0


# ---------------------------------------------------------------- compare two models on a golden set BEFORE any user sees the new one
def sign_test_p(improved: int, worsened: int) -> float:
    n = improved + worsened
    if n == 0:
        return 1.0
    k = min(improved, worsened)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def run_golden(rag, backend, cases) -> list[dict]:
    """cases: (question, gold_doc, gold_phrase); gold_doc None means the library cannot answer. Returns one result per case."""
    from rag import SYSTEM, build_prompt, parse_answer
    rows = []
    for question, doc, phrase in cases:
        order = rag.retrieve(question)
        sources = [{"n": i, "title": rag.chunks[c].title, "text": rag.chunks[c].text, "id": rag.chunks[c].id} for i, c in enumerate(order[:3], 1)]
        comp = backend.complete(SYSTEM, build_prompt(question, sources), 300)
        parsed = parse_answer(comp.text, sources)
        if doc is None:
            ok = parsed["refused"]
        else:
            ok = (not parsed["refused"]) and phrase.lower() in comp.text.lower()
        rows.append({"question": question, "answerable": doc is not None, "ok": ok, "refused": parsed["refused"], "cited": parsed["cited"], "latency_s": comp.latency_s,
                     "cost": comp.cost, "tokens_out": comp.output_tokens})
    return rows


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    answerable = [r for r in rows if r["answerable"]]
    answered = [r for r in rows if not r["refused"]]
    lat = sorted(r["latency_s"] for r in rows)
    return {"n": n, "ok": sum(r["ok"] for r in rows) / n, "wrong_refusal": sum(r["refused"] for r in answerable) / max(1, len(answerable)),
            "cited": sum(r["cited"] for r in answered) / max(1, len(answered)), "p95_latency_s": lat[max(0, math.ceil(0.95 * n) - 1)],
            "cost_per_1k": sum(r["cost"] for r in rows) / n * 1000}


def gate_release(old_rows: list[dict], new_rows: list[dict], max_cited_drop: float = 0.05, max_latency_increase: float = 0.25) -> dict:
    """May the new model replace the old one? Fails on a significant drop in correctness, a drop in citation rate, or a big latency increase."""
    old, new = summarise(old_rows), summarise(new_rows)
    improved = sum(1 for a, b in zip(old_rows, new_rows) if b["ok"] and not a["ok"])
    worsened = sum(1 for a, b in zip(old_rows, new_rows) if a["ok"] and not b["ok"])
    p = sign_test_p(improved, worsened)
    failures, warnings = [], []
    if worsened > improved and p < 0.05:
        failures.append(f"correctness got significantly worse ({worsened} cases worse, {improved} better, p = {p:.3f})")
    elif worsened > improved:
        warnings.append(f"correctness moved the wrong way ({worsened} worse, {improved} better) but not provably (p = {p:.2f})")
    if new["cited"] < old["cited"] - max_cited_drop:
        failures.append(f"citation rate fell from {old['cited']:.2f} to {new['cited']:.2f}")
    if new["p95_latency_s"] > old["p95_latency_s"] * (1 + max_latency_increase):
        failures.append(f"p95 latency rose from {old['p95_latency_s']:.2f}s to {new['p95_latency_s']:.2f}s")
    if new["wrong_refusal"] > old["wrong_refusal"] + 0.10:
        failures.append(f"wrong refusals rose from {old['wrong_refusal']:.2f} to {new['wrong_refusal']:.2f}")
    return {"passed": not failures, "failures": failures, "warnings": warnings, "old": old, "new": new, "improved": improved, "worsened": worsened,
            "cost_change_per_1k": new["cost_per_1k"] - old["cost_per_1k"]}
'''),
]

for _name, _source in _CHAPTER_FILES:
    _module = types.ModuleType(_name)
    _module.__file__ = f"<chapter {_name}.py>"
    sys.modules[_name] = _module                       # registered first: dataclasses and cross-imports look the module up by name
    exec(compile(_source, f"<chapter {_name}.py>", "exec"), _module.__dict__)

from vclock import VirtualClock                                                       # noqa: E402,F401
from ragsys import sentences, tokenize                                                # noqa: E402,F401
from backend import (REFUSAL, BackendError, BackendTimeout, Completion, FakeBackend, ModelSpec, tokens_of)   # noqa: E402,F401

# The chapter's models.toml, as plain data (illustrative prices; every model is pinned to an exact version).
SPECS = {
    "kestrel-chat@2025-01-15": ModelSpec("kestrel-chat", "2025-01-15", 1.0, 5.0, 0.40, 60, "v1"),
    "kestrel-chat@2025-04-02": ModelSpec("kestrel-chat", "2025-04-02", 0.5, 2.5, 0.25, 90, "v2"),
    "kestrel-chat@2025-06-10": ModelSpec("kestrel-chat", "2025-06-10", 0.5, 2.5, 0.25, 90, "v3bad"),
    "kestrel-mini@2025-02-01": ModelSpec("kestrel-mini", "2025-02-01", 0.2, 1.0, 0.15, 120, "mini"),
}
OLD, V2, V3, MINI = "kestrel-chat@2025-01-15", "kestrel-chat@2025-04-02", "kestrel-chat@2025-06-10", "kestrel-mini@2025-02-01"
from cache import ResponseCache, cache_key, normalise_question                       # noqa: E402,F401
from observability import (AlertRule, JsonLogger, Metrics, RequestRecord, Trace, evaluate_alerts, percentile, window_stats)   # noqa: E402,F401
from rag import SYSTEM, Pipeline, ServiceConfig, ServiceError, build_prompt, parse_answer       # noqa: E402,F401
from ragsys import Config, RagSystem                                                  # noqa: E402,F401
from release import ModelRouter, gate_release, run_golden, sign_test_p, sticky_bucket, summarise   # noqa: E402,F401
from resilience import ReliableBackend                                                # noqa: E402,F401

# A tiny slice of the chapter's kestrel_docs.DOCS (four documents, copied verbatim): enough for retrieval, small enough to read.
DOCS = [
    {"id": "returns-policy", "title": "Returns and Refunds Policy", "type": "policy", "year": 2025, "sections": [
        ("Return window", "You may return unused items in their original packaging within 30 days of delivery. Items that show signs of use cannot be accepted."),
        ("Refunds", "Approved returns are reimbursed to the original payment method within 7 business days of arrival at our warehouse. Refunds are never paid in cash."),
        ("Exceptions", "Items marked Final Sale cannot be returned. Return shipping is free for defective items; for any other return the customer pays a $6.95 shipping label.")]},
    {"id": "warranty", "title": "Warranty Terms", "type": "policy", "year": 2024, "sections": [
        ("Coverage", "Kestrel tents carry a 5-year limited warranty on frames and fabric. Sleeping bag zips are covered for 2 years. The warranty covers manufacturing defects, not normal wear or damage from misuse."),
        ("Making a claim", "To make a warranty claim, open a case in the support portal and include your order number and photos of the problem. We decide between repair and replacement within 10 days.")]},
    {"id": "shipping", "title": "Shipping and Delivery", "type": "policy", "year": 2025, "sections": [
        ("Domestic", "Standard shipping takes 3-5 business days. Express shipping takes 1-2 business days and is not available to PO boxes. Orders over $75 ship free with standard shipping."),
        ("International", "International orders take 8-14 business days. Customs duties and import taxes are the buyer's responsibility.")]},
    {"id": "tent-aurora-3", "title": "Aurora 3 Tent", "type": "product", "year": 2025, "sections": [
        ("Overview", "The Aurora 3 is a 3-person, 3-season tent weighing 2.9 kg. Its aluminium poles let one person pitch it in about 6 minutes."),
        ("Specifications", "Packed size is 48 x 16 cm. The fly has a waterproof rating of 3000 mm. A footprint groundsheet is sold separately.")]},
]


class TokenBucket:
    """A per-user rate limit: a burst of `capacity` requests, refilled at `rate` per second (virtual or real clock).
    take(user) returns 0.0 if the request is allowed, otherwise the seconds to wait.  (The chapter's app.py class, verbatim.)"""

    def __init__(self, clock, capacity: float = 5, rate: float = 1.0):
        self.clock, self.capacity, self.rate = clock, capacity, rate
        self.levels: dict[str, tuple[float, float]] = {}

    def take(self, user: str) -> float:
        now = self.clock.time()
        level, last = self.levels.get(user, (self.capacity, now))
        level = min(self.capacity, level + (now - last) * self.rate)
        if level >= 1:
            self.levels[user] = (level - 1, now)
            return 0.0
        self.levels[user] = (level, now)
        return (1 - level) / self.rate


def make_service(*, cache_ttl=3600.0, cache_size=1000, **cfg):
    """The chapter's make_service (section 3.2) over the four-document library: (pipeline, router, backends, clock, metrics, logger)."""
    clock = VirtualClock()
    backends = {m: FakeBackend(s, clock) for m, s in SPECS.items()}
    router = ModelRouter(backends, OLD, clock, fallback=MINI)
    metrics, logger = Metrics(), JsonLogger()
    cache = ResponseCache(clock, ttl_s=cache_ttl, max_items=cache_size) if cache_ttl else None
    rag = RagSystem(DOCS, Config())
    return Pipeline(rag, router.backend_for, clock, metrics, logger, cache, ServiceConfig(**cfg)), router, backends, clock, metrics, logger
