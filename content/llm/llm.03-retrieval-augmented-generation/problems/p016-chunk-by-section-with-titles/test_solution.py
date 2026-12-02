from solution import Chunk, chunk_document

DOC = {"id": "returns-policy", "title": "Returns and Refunds Policy", "type": "policy", "year": 2025, "sections": [
    ("Return window", "You may return unused items in their original packaging within 30 days of delivery. Items that show signs of use cannot be accepted."),
    ("Refunds", "Approved returns are reimbursed to the original payment method within 7 business days of arrival at our warehouse. Refunds are never paid in cash."),
    ("Exceptions", "Items marked Final Sale cannot be returned. Return shipping is free for defective items; for any other return the customer pays a $6.95 shipping label.")]}


def test_one_chunk_per_short_section_with_ids_pages_and_titles():
    ch = chunk_document(DOC)
    assert [c.id for c in ch] == ["returns-policy:0", "returns-policy:1", "returns-policy:2"], "Chunk ids must be '<doc id>:<number>', numbered from 0 in document order."
    assert [c.page for c in ch] == [1, 2, 3] and [c.heading for c in ch] == ["Return window", "Refunds", "Exceptions"], "Each chunk needs the page (sections count from 1) and the heading of its section."
    assert ch[1].text == DOC["sections"][1][1], "the reader sees the original text."
    assert ch[1].index_text == "Returns and Refunds Policy. Refunds. " + DOC["sections"][1][1], "the index sees 'title. heading. text'."
    assert ch[0].meta == {"title": "Returns and Refunds Policy", "type": "policy", "year": 2025} and ch[0].doc_id == "returns-policy", "meta must carry title, type and year from the document, and doc_id must be the document id."


def test_without_titles():
    ch = chunk_document(DOC, with_title=False)
    assert all(c.index_text == c.text for c in ch), "With with_title=False the index text must be exactly the chunk text."


def test_a_long_section_is_split_by_sentences_and_keeps_its_page():
    ch = chunk_document(DOC, "section", size=100)
    assert len(ch) == 6 and [c.page for c in ch] == [1, 1, 2, 2, 3, 3], "each section is longer than 100 characters: split by sentences, same page."
    assert [c.id for c in ch] == [f"returns-policy:{i}" for i in range(6)], "numbering runs over the whole document."
    assert ch[5].heading == "Exceptions" and ch[5].text.startswith("Return shipping is free"), "The last chunk must belong to the 'Exceptions' section and hold its last sentence, 'Return shipping is free ...'."


def test_the_fixed_strategy_is_blind_to_sections():
    ch = chunk_document(DOC, "fixed", size=80, overlap=0)
    whole = " ".join(t for _, t in DOC["sections"])
    assert "".join(c.text for c in ch).replace(" ", "") == whole.replace(" ", ""), "fixed chunks cover the joined text."
    assert all(c.page == 1 and c.heading == "" for c in ch) and all(len(c.text) <= 80 for c in ch), "The fixed strategy ignores sections: every chunk has page 1, an empty heading and at most 80 characters."
    assert ch[0].index_text.startswith("Returns and Refunds Policy. . "), "index_text still adds the title (and an empty heading)."


def test_the_sentence_strategy_always_splits():
    ch = chunk_document(DOC, "sentence", size=400)
    assert len(ch) == 3, "every section fits in 400 characters: one sentence group each."
    assert isinstance(ch[0], Chunk), "chunk_document must return Chunk objects."
