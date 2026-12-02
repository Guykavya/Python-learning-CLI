"""conftest: the chapter's code (llm.07 sections 2.1 to 2.2), copied VERBATIM, one chapter file per string below.
vclock.py, ragsys.py, backend.py are loaded as modules with those names, so `import backend` and `from vclock import VirtualClock` work exactly as in the chapter.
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
