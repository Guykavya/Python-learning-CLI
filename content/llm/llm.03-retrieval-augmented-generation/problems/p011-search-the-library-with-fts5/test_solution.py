import sqlite3

import pytest

from solution import fts_search

DOCS = {
    "returns": "You may return unused items within 30 days of delivery. Refunds go to the original payment method.",
    "warranty": "Kestrel tents carry a 5-year limited warranty on frames and fabric.",
    "shipping": "Standard shipping takes 3-5 business days. Orders over 75 dollars ship free.",
    "care": "Never machine wash a tent. Clean it with mild soap and lukewarm water.",
}


@pytest.fixture()
def conn():
    c = sqlite3.connect(":memory:")
    try:
        c.execute("CREATE VIRTUAL TABLE fts USING fts5(text, doc_id UNINDEXED, tokenize = 'porter unicode61')")
    except sqlite3.OperationalError:
        pytest.fail("your Python's SQLite has no FTS5 module: install a Python build whose sqlite3 includes FTS5 (the official python.org builds do).")
    c.executemany("INSERT INTO fts (text, doc_id) VALUES (?, ?)", [(t, d) for d, t in DOCS.items()])
    yield c
    c.close()


def test_a_normal_question(conn):
    assert fts_search(conn, "How long is the warranty on tents?")[0] == "warranty", "The warranty question must rank the 'warranty' document first: build the MATCH query from the question's content words, with quotes."
    assert fts_search(conn, "refund for my return")[0] == "returns", "porter stemming in the table matches refunds and refund."


@pytest.mark.parametrize("question", ['refund AND', 'NEAR(', '"quoted', 'warr*', 'text:refund', '-refund', 'OR OR NOT', "'; DROP TABLE fts; --", "(((", "tent^2"])
def test_hostile_questions_never_raise(conn, question):
    out = fts_search(conn, question)
    assert isinstance(out, list), "quote every word so FTS5 never sees an operator."
    assert conn.execute("SELECT count(*) FROM fts").fetchone()[0] == 4, "the table must survive any question."


def test_operator_words_are_plain_words(conn):
    assert fts_search(conn, "NOT warranty")[0] == "warranty", "NOT must not exclude the warranty: quoted, it is just a word."


def test_nothing_to_search_for(conn):
    assert fts_search(conn, "what is the ???") == [], "only stop words and punctuation: return [] without running MATCH."
    assert fts_search(conn, "") == [], "An empty question must give [] without running MATCH."


def test_the_limit(conn):
    assert len(fts_search(conn, "tent tents shipping return", limit=2)) == 2, "limit=2 must return at most 2 rows: pass the limit to the SQL (LIMIT ?)."
