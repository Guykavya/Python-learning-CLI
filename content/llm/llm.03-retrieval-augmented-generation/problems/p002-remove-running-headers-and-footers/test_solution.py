from solution import remove_repeated_lines


def book(bodies, header="Kestrel Outdoor Gear", footer="Page {n} of {total}"):
    return [f"{header}\n{b}\n" + footer.format(n=i, total=len(bodies)) for i, b in enumerate(bodies, 1)]


def test_headers_and_numbered_footers_go():
    pages = book(["Returns within 30 days.", "Refunds in 7 days.", "Final Sale items.", "Free return shipping."])
    out = remove_repeated_lines(pages)
    assert [p.strip() for p in out] == ["Returns within 30 days.", "Refunds in 7 days.", "Final Sale items.", "Free return shipping."], \
        f"the header and 'Page n of 4' (digits masked) are on every page: remove them. Got {out}"
    assert len(out) == 4, "Return one string per page: the output must have as many pages as the input."


def test_a_line_below_the_fraction_stays():
    pages = book(["Note A", "Note A", "Unique C", "Unique D"])
    out = remove_repeated_lines(pages)
    assert sum("Note A" in p for p in out) == 2, "'Note A' is on 2 of 4 pages (50% < 60%): keep it."


def test_a_line_repeated_on_one_page_counts_once():
    pages = ["Warning\nWarning\nWarning\nbody one", "body two", "body three", "body four"]
    assert remove_repeated_lines(pages)[0].count("Warning") == 3, "count lines once per page: 'Warning' is on 1 page of 4."


def test_few_pages_are_left_alone():
    two = ["Header\nA", "Header\nB"]
    assert remove_repeated_lines(two) == two, "with fewer than 3 pages there is not enough evidence: change nothing."
    assert remove_repeated_lines([]) == [], "An empty list of pages must give an empty list, not an error."


def test_min_fraction_is_used():
    pages = book(["Note A", "Note A", "Unique C", "Unique D"])
    assert all("Note A" not in p for p in remove_repeated_lines(pages, min_fraction=0.5)), "with min_fraction 0.5 a line on 2 of 4 pages is boilerplate."
