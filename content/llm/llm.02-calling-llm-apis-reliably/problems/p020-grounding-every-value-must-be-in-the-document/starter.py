import re


def check_grounded(invoice, document):
    problems = []
    if invoice.vendor not in document:
        problems.append(f"vendor {invoice.vendor!r} does not appear in the document")
    return problems
