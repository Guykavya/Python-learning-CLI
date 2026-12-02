"""conftest: the chapter's code, copied verbatim: the test bench. You never import this file in solution.py."""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import statistics
import time
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import numpy as np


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
    {"id": "tent-summit-4", "title": "Summit 4 Tent", "type": "product", "year": 2024, "sections": [
        ("Overview", "The Summit 4 is a 4-person, 4-season expedition tent built for snow and high wind. It weighs 4.6 kg and uses a reinforced pole frame."),
        ("Specifications", "The fly has a waterproof rating of 5000 mm. The tent is rated for a snow load of 40 cm.")]},
    {"id": "sleeping-bag-ember", "title": "Ember Sleeping Bag", "type": "product", "year": 2025, "sections": [
        ("Warmth", "The Ember has a comfort rating of -5 C and is filled with 800 fill power goose down. It weighs 1.2 kg and has a hood and a draft tube along the zip."),
        ("Washing", "Wash the Ember in a front-loading machine with a down-specific detergent and dry it on low heat with clean tennis balls.")]},
    {"id": "care-guide", "title": "Gear Care Guide", "type": "guide", "year": 2023, "sections": [
        ("Tents", "Never machine wash a tent. Clean it with mild soap and lukewarm water, and let it dry completely before storage to prevent mildew."),
        ("Waterproofing", "Re-apply a waterproofing spray to the tent fly every season, or whenever water stops beading on the fabric.")]},
    {"id": "sizing-guide", "title": "Jacket Sizing Guide", "type": "guide", "year": 2024, "sections": [
        ("Choosing a size", "Measure your chest in centimetres and compare it with the chart. If you are between two sizes, size up so there is room for layers underneath.")]},
    {"id": "rain-jacket-nimbus", "title": "Nimbus Rain Jacket", "type": "product", "year": 2025, "sections": [
        ("Details", "The Nimbus is a 2.5 layer rain jacket weighing only 310 g. It has pit zips for ventilation, is made from recycled fabric and fits true to size.")]},
    {"id": "privacy-policy", "title": "Privacy Policy", "type": "policy", "year": 2025, "sections": [
        ("Data we keep", "We keep order records for 7 years to meet tax law. We never sell personal data. You can opt out of marketing emails at any time using the link in each email."),
        ("Contact", "Questions about your data can be sent to the privacy team at privacy@kestrel.example.")]},
    {"id": "loyalty-program", "title": "Trail Points Loyalty Programme", "type": "policy", "year": 2025, "sections": [
        ("Earning", "Members earn 1 point per $1 spent. Every 500 points can be exchanged for a $5 reward. Members get early access to seasonal sales."),
        ("Expiry", "Points expire after 18 months without any purchase.")]},
    {"id": "faq-general", "title": "Frequently Asked Questions", "type": "faq", "year": 2025, "sections": [
        ("Contact", "Support chat is open 8 am to 8 pm, Monday to Saturday. Gift cards never expire."),
        ("Prices and repairs", "We will match a competitor's advertised price within 14 days of purchase. A broken zip can be repaired by our workshop for a flat fee of $12.")]},
]


# Look-alike products make retrieval harder: the same sentence shapes with different names and numbers.
_TENTS = [("Aurora 2", "aurora-2", 2, "3-season", 2.1, 2000), ("Summit 2", "summit-2", 2, "4-season", 3.4, 4000), ("Summit 3", "summit-3", 3, "4-season", 4.0, 4500),
          ("Dune 4", "dune-4", 4, "3-season", 3.8, 3000)]
_BAGS = [("Cinder", "sleeping-bag-cinder", 0, 1.0, 650), ("Spark", "sleeping-bag-spark", 5, 0.9, 600), ("Frost", "sleeping-bag-frost", -15, 1.9, 850)]
_JACKETS = [("Squall", "rain-jacket-squall", 2.5, 340), ("Drizzle", "rain-jacket-drizzle", 2.0, 280), ("Gale", "rain-jacket-gale", 3.0, 520)]
for _name, _id, _p, _season, _kg, _mm in _TENTS:
    DOCS.append({"id": f"tent-{_id}", "title": f"{_name} Tent", "type": "product", "year": 2024, "sections": [
        ("Overview", f"The {_name} is a {_p}-person, {_season} tent weighing {_kg} kg."),
        ("Specifications", f"The fly has a waterproof rating of {_mm} mm.")]})
for _name, _id, _c, _kg, _fp in _BAGS:
    DOCS.append({"id": _id, "title": f"{_name} Sleeping Bag", "type": "product", "year": 2024, "sections": [
        ("Warmth", f"The {_name} has a comfort rating of {_c} C and is filled with {_fp} fill power down. It weighs {_kg} kg.")]})
for _name, _id, _layers, _g in _JACKETS:
    DOCS.append({"id": _id, "title": f"{_name} Rain Jacket", "type": "product", "year": 2024, "sections": [
        ("Details", f"The {_name} is a {_layers} layer rain jacket weighing {_g} g. It fits true to size.")]})

QUESTIONS = [
    ("How long do I have to return an unused item?", "returns-policy", "30 days"),
    ("Can I get my money back for a sale item?", "returns-policy", "Final Sale"),
    ("How long does a refund take to arrive?", "returns-policy", "7 business days"),
    ("Who pays for return postage when the item is faulty?", "returns-policy", "free for defective"),
    ("How long is the warranty on tents?", "warranty", "5-year"),
    ("What do I need to make a warranty claim?", "warranty", "order number"),
    ("Does free delivery apply to my $80 order?", "shipping", "over $75"),
    ("How many days does express shipping take?", "shipping", "1-2 business days"),
    ("Who pays customs duties on international orders?", "shipping", "Customs duties"),
    ("How much does the Aurora 3 tent weigh?", "tent-aurora-3", "2.9 kg"),
    ("What is the waterproof rating of the Summit 4?", "tent-summit-4", "5000 mm"),
    ("Which tent can handle snow and high wind?", "tent-summit-4", "snow"),
    ("How warm is the Ember sleeping bag?", "sleeping-bag-ember", "-5 C"),
    ("Can I put my tent in the washing machine?", "care-guide", "Never machine wash"),
    ("How often should I re-waterproof a tent?", "care-guide", "every season"),
    ("What size should I buy if I am between two sizes?", "sizing-guide", "size up"),
    ("How heavy is the Nimbus rain jacket?", "rain-jacket-nimbus", "310 g"),
    ("How long do you keep my order data?", "privacy-policy", "7 years"),
    ("How many Trail Points do I earn per dollar?", "loyalty-program", "1 point per $1"),
    ("When do my loyalty points expire?", "loyalty-program", "18 months"),
    ("What hours is the customer support chat open?", "faq-general", "8 am"),
    ("Do gift cards expire?", "faq-general", "never expire"),
    ("Will you match a competitor's price?", "faq-general", "match a competitor"),
    ("How much does a zip repair cost?", "faq-general", "$12"),
    # not answerable from this library
    ("Do you sell climbing ropes?", None, None),
    ("Who is the chief executive of Kestrel?", None, None),
    ("Does the Aurora 3 come in red?", None, None),
    ("How long does shipping to Antarctica take?", None, None),
    ("How much does the Summit 4 cost?", None, None),
    ("Is the Ember sleeping bag vegan?", None, None),
    ("Do you have a shop in Berlin?", None, None),
    ("What is a good recipe for chocolate cake?", None, None),
]


# Paraphrased questions: they share (almost) no content words with the passage that answers them.
HARD_QUESTIONS = [
    ("Is there a fee to send back a broken product?", "returns-policy", "free for defective"),
    ("Do I pay anything for delivery if I spend more than eighty dollars?", "shipping", "over $75"),
    ("How do I stop my shelter from going mouldy?", "care-guide", "mildew"),
    ("How do I get compensated when I send gear back?", "returns-policy", "reimbursed"),
    ("At what temperature will I stay comfortable in the Ember?", "sleeping-bag-ember", "-5 C"),
    ("Can I earn rewards for shopping with you?", "loyalty-program", "Members earn"),
    ("Is anyone available to chat at the weekend?", "faq-general", "Monday to Saturday"),
    ("Will you fix a snapped pole for free?", "warranty", "frames and fabric"),
    ("Can I throw my down bag in the dryer?", "sleeping-bag-ember", "dry it on low heat"),
    ("Which of your shelters suits a blizzard?", "tent-summit-4", "snow"),
    ("Who do I write to about my personal information?", "privacy-policy", "privacy@kestrel"),
    ("What does a mended zipper set me back?", "faq-general", "$12"),
]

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

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class EvalCase:
    id: str
    question: str
    answerable: bool
    gold_doc: str | None = None
    gold_phrase: str | None = None
    tags: tuple = ()
    source: str = "hand"                 # "hand" or "synthetic"


def kestrel_cases(kd) -> list[EvalCase]:
    """The hand-written questions of llm.03, as EvalCases."""
    cases = [EvalCase(f"n{i:02d}", q, True, d, p, ("normal",)) for i, (q, d, p) in enumerate([x for x in kd.QUESTIONS if x[1]], 1)]
    cases += [EvalCase(f"p{i:02d}", q, True, d, p, ("paraphrased",)) for i, (q, d, p) in enumerate(kd.HARD_QUESTIONS, 1)]
    cases += [EvalCase(f"u{i:02d}", q, False, None, None, ("unanswerable", "off-library")) for i, (q, d, p) in enumerate([x for x in kd.QUESTIONS if not x[1]], 1)]
    return cases


def generate_synthetic(docs) -> list[EvalCase]:
    """Template questions from document text. Cheap and plentiful, but narrow: it only asks what the templates know."""
    cases, n = [], 0
    for d in docs:
        if d["type"] != "product":
            continue
        text = " ".join(t for _, t in d["sections"])
        title = d["title"]
        for pattern, template, unit, tag in [(r"weigh(?:ing|s) ([\d.]+) (kg|g)\b", "How much does the {t} weigh?", None, "numeric"),
                                              (r"waterproof rating of (\d+) mm", "What is the waterproof rating of the {t}?", "mm", "numeric"),
                                              (r"comfort rating of (-?\d+) C", "What is the comfort rating of the {t}?", "C", "numeric")]:
            m = re.search(pattern, text)
            if m:
                n += 1
                phrase = f"{m.group(1)} {m.group(2) if unit is None else unit}"
                cases.append(EvalCase(f"s{n:02d}", template.format(t=title), True, d["id"], phrase, ("synthetic", tag), "synthetic"))
        n += 1
        cases.append(EvalCase(f"s{n:02d}", f"What colour is the {title}?", False, None, None, ("synthetic", "unanswerable", "attribute-missing"), "synthetic"))
    return cases


def tokens(text: str) -> set:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def near_duplicates(cases, threshold: float = 0.8) -> list[tuple[str, str, float]]:
    out = []
    for i, a in enumerate(cases):
        for b in cases[i + 1:]:
            ta, tb = tokens(a.question), tokens(b.question)
            jac = len(ta & tb) / len(ta | tb) if ta | tb else 0.0
            if jac >= threshold:
                out.append((a.id, b.id, round(jac, 2)))
    return out


def drop_duplicates_of(hand, synthetic):
    """Remove synthetic cases that ask for the same fact (same gold document and phrase) as a hand-written case.
    Otherwise one fact is counted twice and the system's score on it counts double. Returns (kept, removed)."""
    seen = {(c.gold_doc, c.gold_phrase) for c in hand if c.answerable}
    kept = [c for c in synthetic if not (c.answerable and (c.gold_doc, c.gold_phrase) in seen)]
    return kept, [c for c in synthetic if c not in kept]


def validate_cases(cases, docs) -> list[str]:
    """Problems that would make every later number meaningless."""
    problems, seen = [], set()
    text_of = {d["id"]: " ".join(t for _, t in d["sections"]).lower() for d in docs}
    for c in cases:
        if c.id in seen:
            problems.append(f"{c.id}: duplicate id")
        seen.add(c.id)
        if not c.question.strip().endswith("?"):
            problems.append(f"{c.id}: the question does not end with '?'")
        if c.answerable:
            if not c.gold_doc or not c.gold_phrase:
                problems.append(f"{c.id}: an answerable case needs gold_doc and gold_phrase")
            elif c.gold_doc not in text_of:
                problems.append(f"{c.id}: gold document {c.gold_doc!r} does not exist")
            elif c.gold_phrase.lower() not in text_of[c.gold_doc]:
                problems.append(f"{c.id}: the gold phrase {c.gold_phrase!r} is not in {c.gold_doc}")
        elif c.gold_doc or c.gold_phrase:
            problems.append(f"{c.id}: an unanswerable case must not have a gold answer")
    return problems


def dataset_hash(cases) -> str:
    """A fingerprint of the dataset: change one character of one question and it changes."""
    payload = json.dumps([asdict(c) for c in sorted(cases, key=lambda c: c.id)], sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()[:12]


def split_dev_test(cases, test_fraction: float = 0.3, salt: str = "v1"):
    """Deterministic split by hashing the case id: the same case is always on the same side, even when cases are added."""
    dev, test = [], []
    for c in cases:
        h = int(hashlib.sha256((salt + c.id).encode()).hexdigest(), 16) % 1000 / 1000
        (test if h < test_fraction else dev).append(c)
    return dev, test


def save_jsonl(cases, path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps({**asdict(c), "tags": list(c.tags)}, ensure_ascii=False) + "\n")


def load_jsonl(path) -> list[EvalCase]:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                row["tags"] = tuple(row.get("tags", ()))
                out.append(EvalCase(**row))
    return out


def cohens_kappa(a: list, b: list) -> float:
    """Agreement between two labellers beyond what chance would give. 1 = perfect, 0 = chance, <0 = worse than chance."""
    n = len(a)
    if n == 0 or n != len(b):
        raise ValueError("need two non-empty lists of equal length")
    labels = sorted(set(a) | set(b))
    observed = sum(x == y for x, y in zip(a, b)) / n
    expected = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)

import re
from collections import Counter


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())


def normalise(text: str) -> str:
    return " ".join(words(text))


def exact_match(pred: str, gold: str) -> bool:
    return normalise(pred) == normalise(gold)


def contains_phrase(pred: str, phrase: str) -> bool:
    return normalise(phrase) in normalise(pred)


def token_f1(pred: str, gold: str) -> float:
    """Overlap of words between the answer and a reference: F1 of precision and recall over word counts."""
    p, g = Counter(words(pred)), Counter(words(gold))
    common = sum((p & g).values())
    if not p or not g or common == 0:
        return 0.0
    precision, recall = common / sum(p.values()), common / sum(g.values())
    return 2 * precision * recall / (precision + recall)


def rouge1_recall(pred: str, ref: str) -> float:
    """What share of the reference's words does the answer contain? (ROUGE-1 recall.)"""
    r, p = Counter(words(ref)), Counter(words(pred))
    return sum((r & p).values()) / sum(r.values()) if r else 0.0


EVAL_STOP = {"a", "an", "the", "is", "are", "of", "to", "in", "and", "or", "it", "for", "on", "with", "that", "this", "be", "by", "at"}


def support_score(answer: str, sources: list[str]) -> float:
    """Faithfulness proxy: share of the answer's content words that appear in the cited sources. Numbers that do NOT appear
    in the sources count as total failure (0.0), because an invented figure is the worst kind of unsupported claim."""
    src = set(words(" ".join(sources)))
    content = [w for w in words(answer) if w not in EVAL_STOP]
    if not content:
        return 1.0
    if any(re.fullmatch(r"-?\d+(?:\.\d+)?", w) and w not in src for w in content):
        return 0.0
    return sum(w in src for w in content) / len(content)


def gold_sentence(doc_text: str, phrase: str) -> str:
    for s in re.split(r"(?<=[.!?])\s+", doc_text):
        if phrase.lower() in s.lower():
            return s.strip()
    return ""


def score_case(case, result, chunk_text: dict, doc_text: dict) -> dict:
    """Scores for one case. Metrics that do not apply (retrieval on an unanswerable question) are None."""
    s = {"latency_ms": result.latency_ms, "prompt_tokens": result.prompt_tokens}
    if not case.answerable:
        s.update(retrieval_hit=None, rr=None, correct=None, wrong_refusal=None, token_f1=None, support=None, cite_ok=None,
                 false_answer=0 if result.refused else 1, ok=1 if result.refused else 0)
        return s
    rel = [i for i, cid in enumerate(result.retrieved) if cid.split(":")[0] == case.gold_doc and case.gold_phrase.lower() in chunk_text[cid].lower()]
    cited_text = [chunk_text[c] for c in result.cited]
    correct = (not result.refused) and contains_phrase(result.answer, case.gold_phrase)
    cite_ok = bool(result.cited) and all(case.gold_phrase.lower() in chunk_text[c].lower() for c in result.cited)
    ref = gold_sentence(doc_text[case.gold_doc], case.gold_phrase)
    s.update(retrieval_hit=1 if rel else 0, rr=1 / (rel[0] + 1) if rel else 0.0, correct=1 if correct else 0,
             wrong_refusal=1 if result.refused else 0, token_f1=0.0 if result.refused else token_f1(result.answer, ref),
             support=None if result.refused else support_score(result.answer, cited_text), cite_ok=1 if cite_ok else 0,
             false_answer=None, ok=1 if correct else 0)
    return s


import types as _types

KD = _types.SimpleNamespace(QUESTIONS=QUESTIONS, HARD_QUESTIONS=HARD_QUESTIONS)


def factory(cfg):
    return RagSystem(DOCS, Config(**cfg))
