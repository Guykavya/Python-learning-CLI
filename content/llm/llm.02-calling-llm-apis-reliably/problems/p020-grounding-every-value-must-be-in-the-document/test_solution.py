from types import SimpleNamespace as NS

from solution import check_grounded

DOC = "Invoice  INV-001 from ACME   Ltd:\n2 widgets at 1,234.50 USD and 1 cable at 9.99 USD, total 2,478.99 USD."


def inv(**kw):
    base = dict(vendor="Acme Ltd", invoice_number="INV-001", total=2478.99,
                lines=[NS(quantity=2, unit_price=1234.5), NS(quantity=1, unit_price=9.99)])
    base.update(kw)
    return NS(**base)


def test_a_grounded_invoice_has_no_problems():
    assert check_grounded(inv(), DOC) == [], "case and whitespace differ ('ACME   Ltd'), and 1,234.50 is the number 1234.5: all grounded."


def test_an_invented_vendor_is_caught():
    p = check_grounded(inv(vendor="Globex Corporation"), DOC)
    assert len(p) == 1 and "vendor" in p[0] and "Globex Corporation" in p[0], "Exactly one problem must be found for an invented vendor, and the text must name the field (vendor) and the invented value."


def test_an_invented_invoice_number_is_caught():
    p = check_grounded(inv(invoice_number="INV-777"), DOC)
    assert len(p) == 1 and "invoice_number" in p[0], "Exactly one problem must be found for an invented invoice number, and the text must name the field invoice_number."


def test_numbers_must_appear_as_numbers():
    p = check_grounded(inv(total=2479.0), DOC)
    assert p == ["total 2479.0 does not appear in the document"] or (len(p) == 1 and "total" in p[0]), "2479.0 is not in the document (2,478.99 is)."
    p = check_grounded(inv(lines=[NS(quantity=2, unit_price=1234.0), NS(quantity=1, unit_price=9.99)]), DOC)
    assert len(p) == 1 and "lines.0.unit_price" in p[0], "name the line by its index: lines.0.unit_price."


def test_the_order_of_the_problems():
    bad = inv(vendor="Globex", invoice_number="X-1", total=5.5, lines=[NS(quantity=1, unit_price=3.0), NS(quantity=1, unit_price=9.99)])
    p = check_grounded(bad, DOC)
    assert [s.split()[0] for s in p] == ["vendor", "invoice_number", "lines.0.unit_price", "total"], f"vendor, invoice_number, line prices, total: got {p}"


def test_a_number_split_across_whitespace_is_not_invented_by_normalising():
    assert check_grounded(inv(vendor="acme ltd"), DOC) == [], "the comparison ignores case."
    assert check_grounded(inv(vendor="Acme  Ltd"), DOC) == [], "and runs of whitespace in the value too."
