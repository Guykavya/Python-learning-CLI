from conftest import make_pdf
from solution import read_pdf


def test_pages_and_title(tmp_path):
    f = tmp_path / "returns.pdf"
    f.write_bytes(make_pdf([["Refund policy", "Returns within 30 days."], ["Page two"]], title="Returns and Refunds"))
    out = read_pdf(f)
    assert out["title"] == "Returns and Refunds", "read the title from the PDF's metadata."
    assert len(out["pages"]) == 2 and "Returns within 30 days." in out["pages"][0] and out["pages"][1].startswith("Page two"), "Return one string per page, in order: page 1 holds 'Returns within 30 days.' and page 2 starts with 'Page two'."


def test_an_empty_page_is_kept(tmp_path):
    f = tmp_path / "gap.pdf"
    f.write_bytes(make_pdf([["First"], [], ["Third"]], title="Gap"))
    pages = read_pdf(str(f))["pages"]
    assert len(pages) == 3 and pages[1].strip() == "" and "Third" in pages[2], "keep an empty page as an empty string so page 3 stays page 3."


def test_missing_title_falls_back_to_the_file_name(tmp_path):
    f = tmp_path / "policy_2025_returns.pdf"
    f.write_bytes(make_pdf([["Body"]], title=""))
    assert read_pdf(f)["title"] == "policy_2025_returns", "no title in the metadata: use the file's stem."


def test_brackets_survive(tmp_path):
    f = tmp_path / "b.pdf"
    f.write_bytes(make_pdf([["line one (with brackets)"]], title="B"))
    assert "line one (with brackets)" in read_pdf(f)["pages"][0], "Brackets in the page text must survive: do not strip or mis-decode the ( and ) characters when you read the text."
