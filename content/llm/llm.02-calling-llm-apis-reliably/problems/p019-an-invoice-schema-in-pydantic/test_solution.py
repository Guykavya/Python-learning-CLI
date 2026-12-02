import datetime
import copy

import pytest
from pydantic import ValidationError

from solution import Invoice, InvoiceLine

GOOD = {"vendor": "Acme Ltd", "invoice_number": "INV-001", "currency": "USD", "date": "2025-03-01",
        "lines": [{"description": "Widget", "quantity": 2, "unit_price": 5.0}], "total": 10.0}


def locs(data):
    with pytest.raises(ValidationError) as e:
        Invoice.model_validate(data)
    return [tuple(err["loc"]) for err in e.value.errors()]


def changed(**kw):
    d = copy.deepcopy(GOOD)
    d.update(kw)
    return d


def test_a_good_invoice_is_parsed_into_types():
    inv = Invoice.model_validate(GOOD)
    assert inv.date == datetime.date(2025, 3, 1) and isinstance(inv.lines[0], InvoiceLine) and inv.total == 10.0, "A good invoice must be parsed into types: date as datetime.date, lines as InvoiceLine objects, total as a number."


def test_field_constraints_report_their_location():
    assert ("lines", 0, "quantity") in locs(changed(lines=[{"description": "Widget", "quantity": 0, "unit_price": 5.0}])), "quantity must be at least 1."
    assert ("lines", 0, "quantity") in locs(changed(lines=[{"description": "Widget", "quantity": "two", "unit_price": 5.0}])), "quantity must be an integer."
    assert ("lines", 0, "unit_price") in locs(changed(lines=[{"description": "Widget", "quantity": 1, "unit_price": -1.0}])), "unit_price must not be negative."
    assert ("lines", 0, "description") in locs(changed(lines=[{"description": "", "quantity": 1, "unit_price": 1.0}])), "A line description must not be empty."
    assert ("currency",) in locs(changed(currency="dollars")), "currency must be one of USD, EUR, GBP, INR."
    assert ("date",) in locs(changed(date="first of March")), "date must be a real date; text like \"first of March\" must be reported under the date field."
    assert ("vendor",) in locs(changed(vendor="")), "an empty vendor is not a vendor."
    assert ("lines",) in locs(changed(lines=[])), "an invoice needs at least one line."
    missing = {k: v for k, v in GOOD.items() if k != "invoice_number"}
    assert ("invoice_number",) in locs(missing), "A missing invoice_number must be reported under the invoice_number field."


def test_the_total_must_match_the_lines():
    errs = locs(changed(total=11.0))
    assert errs == [()], f"the total rule spans fields: it belongs in a model_validator (location ()), got {errs}."
    ok = Invoice.model_validate(changed(total=10.004))
    assert ok.total == 10.004, "a difference up to 0.01 is rounding, not an error."
    two = changed(lines=[{"description": "A", "quantity": 3, "unit_price": 0.1}, {"description": "B", "quantity": 1, "unit_price": 2.2}], total=2.5)
    assert Invoice.model_validate(two).total == 2.5, "3 x 0.1 + 2.2 = 2.5 after rounding to cents (floating point gives 2.5000000000000004)."


def test_the_total_rule_runs_after_the_fields():
    errs = locs(changed(total=-1.0))
    assert ("total",) in errs, "total must be at least 0."
