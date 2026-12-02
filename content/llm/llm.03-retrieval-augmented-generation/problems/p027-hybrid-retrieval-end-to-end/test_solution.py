import numpy as np
import pytest

from solution import HybridRetriever, rerank_features, rerank_score, tokenize

CHUNKS = [
    {"id": "c0", "title": "Error codes", "text": "Error E-4012 means the stove regulator is blocked."},
    {"id": "c1", "title": "Error codes", "text": "Error E-5100 means the battery is empty."},
    {"id": "c2", "title": "Returns", "text": "Approved returns are reimbursed to the original card."},
    {"id": "c3", "title": "Care", "text": "Tumble dry the sleeping bag on low heat with tennis balls."},
    {"id": "c4", "title": "Aurora 3 Tent", "text": "The fly has a waterproof rating of 3000 mm."},
    {"id": "c5", "title": "Summit 4 Tent", "text": "The fly has a waterproof rating of 5000 mm."},
    {"id": "c6", "title": "Shipping", "text": "Orders over 75 dollars ship free."},
    {"id": "c7", "title": "Care", "text": "Let the shelter dry completely to prevent mildew."},
    {"id": "c8", "title": "Loyalty", "text": "Members collect points on every purchase."},
    {"id": "c9", "title": "Warranty", "text": "Frames and fabric are covered for five years."},
]
QUESTIONS = [("What does E-4012 mean?", "c0"), ("What is the waterproof rating of the Summit 4?", "c5"), ("What does E-5100 mean?", "c1"),
             ("Do orders over 75 dollars ship free?", "c6"), ("How do I get my money back?", "c2"), ("Can I put my down filling in the dryer?", "c3"),
             ("How do I stop my tent going mouldy?", "c7"), ("Can I get rewards for shopping?", "c8")]
CONCEPTS = {"money": "money", "reimburs": "money", "refund": "money", "dollar": "money", "card": "money", "dryer": "dry", "dry": "dry", "tumble": "dry",
            "tent": "tent", "shelter": "tent", "mouldy": "mould", "mildew": "mould", "reward": "points", "point": "points", "shopping": "buy",
            "purchase": "buy", "waterproof": "water", "rain": "water", "battery": "power", "stove": "cook"}
NAMES = sorted(set(CONCEPTS.values()))


class ConceptEmbedder:
    """A stand-in for a semantic embedder: it maps a few words to shared concepts (synonyms meet), and knows nothing else (no codes, no numbers)."""
    def embed(self, texts):
        out = np.zeros((len(texts), len(NAMES)))
        for row, text in enumerate(texts):
            for w in tokenize(text):
                if w in CONCEPTS:
                    out[row, NAMES.index(CONCEPTS[w])] += 1
        return out


def ids(r, positions):
    return [CHUNKS[i]["id"] for i in positions]


def test_rerank_features_as_traced_in_p026():
    q = "How long does a refund take?"
    f = rerank_features(q, "Refunds take up to 7 business days.", "Returns and Refunds Policy")
    assert f == pytest.approx({"coverage": 2 / 3, "bigrams": 0.5, "title": 1 / 3, "numbers": 0.0}), "rerank_features must return coverage, bigrams, title and numbers exactly as traced in p026."
    assert rerank_score(q, "Refunds take up to 7 business days.", "Returns and Refunds Policy") == pytest.approx(2 / 3 + 0.3 + 0.4 / 3), "rerank_score must combine the features with the weights from the problem statement: check each weight."
    assert rerank_features(q, "How long? Refunds take 7 days, refund requests take longer.", "Refund FAQ")["bigrams"] == 1.0, "bigrams must be 1.0 when every query-term pair appears next to each other in the text: compare adjacent terms after tokenising."
    assert rerank_features("ship in 3 days", "ships 3-5 days")["numbers"] == 1.0, "the query number 3 is found."
    assert rerank_features("the and of", "anything") == {"coverage": 0.0, "bigrams": 0.0, "title": 0.0, "numbers": 0.0}, "a query without terms gives zeros."


def test_the_two_retrievers_on_their_own():
    r = HybridRetriever(CHUNKS, ConceptEmbedder())
    kw = sum(rel in ids(r, r.keyword(q)[:3]) for q, rel in QUESTIONS)
    vec = sum(rel in ids(r, r.vector(q)[:3]) for q, rel in QUESTIONS)
    assert (kw, vec) == (4, 6), f"keyword alone should find 4 of 8 answers in its top 3 and vector alone 6, got {kw} and {vec}: check the indexed text 'title. text' and that vector() keeps only similarities above 0."
    assert r.vector("What does E-4012 mean?") == [], "the concept embedder knows no codes: a zero query vector finds nothing."


def test_the_hybrid_finds_every_answer():
    r = HybridRetriever(CHUNKS, ConceptEmbedder())
    missed = [q for q, rel in QUESTIONS if rel not in r.search(q, k=3)]
    assert missed == [], f"fusion plus reranking should keep the right chunk in the top 3 for every question; missed: {missed}"


def test_search_returns_ids_and_respects_k():
    r = HybridRetriever(CHUNKS, ConceptEmbedder())
    out = r.search("What is the waterproof rating of the Summit 4?", k=2)
    assert out[0] == "c5" and len(out) == 2 and all(isinstance(x, str) for x in out), "return chunk ids, best first; the title 'Summit 4 Tent' makes c5 win the reranking."
