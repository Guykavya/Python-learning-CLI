from conftest import make_pdf
from solution import LibraryStore


def library(folder):
    folder.mkdir(exist_ok=True)
    (folder / "returns.pdf").write_bytes(make_pdf([["Return window", "Return unused items within 30 days."], ["Refunds", "Refunds are paid within 7 business days."]], "Returns"))
    (folder / "warranty.pdf").write_bytes(make_pdf([["Coverage", "Tents carry a 5-year warranty."]], "Warranty"))
    (folder / "gaps.pdf").write_bytes(make_pdf([["First page"], [], ["Third page"]], "Gaps"))


def test_first_run_adds_everything(tmp_path):
    library(tmp_path / "pdfs")
    store = LibraryStore(tmp_path / "lib.db")
    rep = store.ingest_folder(tmp_path / "pdfs")
    assert rep == {"added": ["gaps.pdf", "returns.pdf", "warranty.pdf"], "updated": [], "unchanged": [], "removed": []}, f"got {rep}"
    assert store.stats() == {"documents": 3, "chunks": 5}, "one chunk per non-empty page: 2 + 1 + 2."
    pages = store.chunks_of("returns.pdf")
    assert [p for p, _ in pages] == [1, 2] and "Return unused items within 30 days." in pages[0][1], "chunks_of must return (page number, text) pairs in page order, with the page text intact."


def test_an_empty_page_keeps_the_numbering(tmp_path):
    library(tmp_path / "pdfs")
    store = LibraryStore(tmp_path / "lib.db")
    store.ingest_folder(tmp_path / "pdfs")
    assert [p for p, _ in store.chunks_of("gaps.pdf")] == [1, 3], "the empty page 2 is skipped, but page 3 stays page 3."


def test_a_second_run_changes_nothing(tmp_path):
    library(tmp_path / "pdfs")
    store = LibraryStore(tmp_path / "lib.db")
    store.ingest_folder(tmp_path / "pdfs")
    before = store.chunks_of("returns.pdf")
    rep = store.ingest_folder(tmp_path / "pdfs")
    assert rep == {"added": [], "updated": [], "unchanged": ["gaps.pdf", "returns.pdf", "warranty.pdf"], "removed": []}, "same hashes: nothing to do."
    assert store.stats() == {"documents": 3, "chunks": 5} and store.chunks_of("returns.pdf") == before, "idempotent: no duplicates."


def test_a_changed_file_replaces_only_its_chunks(tmp_path):
    library(tmp_path / "pdfs")
    store = LibraryStore(tmp_path / "lib.db")
    store.ingest_folder(tmp_path / "pdfs")
    (tmp_path / "pdfs" / "returns.pdf").write_bytes(make_pdf([["Return window", "Return unused items within 60 days."]], "Returns"))
    rep = store.ingest_folder(tmp_path / "pdfs")
    assert rep["updated"] == ["returns.pdf"] and rep["unchanged"] == ["gaps.pdf", "warranty.pdf"], "Only the changed file may be 'updated'; the others must stay 'unchanged': compare content hashes."
    pages = store.chunks_of("returns.pdf")
    assert len(pages) == 1 and "60 days" in pages[0][1] and "30 days" not in pages[0][1], "the old chunks of the changed file must go."
    assert store.stats() == {"documents": 3, "chunks": 4}, "After the update there must be 3 documents and 4 chunks: delete the old chunks of the changed file."


def test_a_deleted_file_is_removed_and_data_persists(tmp_path):
    library(tmp_path / "pdfs")
    store = LibraryStore(tmp_path / "lib.db")
    store.ingest_folder(tmp_path / "pdfs")
    (tmp_path / "pdfs" / "warranty.pdf").unlink()
    store.db.close()
    reopened = LibraryStore(tmp_path / "lib.db")
    assert reopened.stats() == {"documents": 3, "chunks": 5}, "the database file keeps the data between runs."
    rep = reopened.ingest_folder(tmp_path / "pdfs")
    assert rep["removed"] == ["warranty.pdf"] and reopened.chunks_of("warranty.pdf") == [] and reopened.stats()["documents"] == 2, "A file deleted from the folder must be reported as removed, its chunks deleted and the document count must drop to 2."
