import re


def _norm(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def check_grounded(invoice, document):
    text = _norm(document)
    numbers = [float(m.replace(",", "")) for m in re.findall(r"\d[\d,]*(?:\.\d+)?", document)]

    def has_number(x):
        return any(abs(x - n) < 0.005 for n in numbers)

    problems = []
    if _norm(invoice.vendor) not in text:
        problems.append(f"vendor {invoice.vendor!r} does not appear in the document")
    if _norm(invoice.invoice_number) not in text:
        problems.append(f"invoice_number {invoice.invoice_number!r} does not appear in the document")
    for i, line in enumerate(invoice.lines):
        if not has_number(line.unit_price):
            problems.append(f"lines.{i}.unit_price {line.unit_price} does not appear in the document")
    if not has_number(invoice.total):
        problems.append(f"total {invoice.total} does not appear in the document")
    return problems
