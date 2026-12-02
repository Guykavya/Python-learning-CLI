import hashlib

import pytest

from solution import render_prompt

REG = {
    "extract-v1": "Extract the invoice from: {document}",
    "extract-v2": "You extract invoices.\nReply with JSON like {{\"total\": 1.0}}.\n<doc>\n{document}\n</doc>\nCurrency: {currency}",
}


def test_render_and_hash():
    out = render_prompt(REG, "extract-v1", document="INV-1")
    assert out["text"] == "Extract the invoice from: INV-1" and out["version"] == "extract-v1", "Render the template with the given fields and report the version name that was asked for."
    assert out["sha256"] == hashlib.sha256("Extract the invoice from: INV-1".encode("utf-8")).hexdigest(), "hash the exact rendered text (UTF-8)."


def test_literal_braces_and_several_fields():
    out = render_prompt(REG, "extract-v2", document="Total 5 €", currency="EUR")
    assert out["text"] == 'You extract invoices.\nReply with JSON like {"total": 1.0}.\n<doc>\nTotal 5 €\n</doc>\nCurrency: EUR', "{{ and }} are literal braces."
    assert out["sha256"] == hashlib.sha256(out["text"].encode("utf-8")).hexdigest(), "The hash must be the SHA-256 of the text you return, so hash the rendered text (not the template)."


def test_the_hash_changes_with_every_character_and_is_stable():
    a = render_prompt(REG, "extract-v1", document="INV-1")["sha256"]
    assert a == render_prompt(REG, "extract-v1", document="INV-1")["sha256"], "the same text must give the same hash."
    assert a != render_prompt(REG, "extract-v1", document="INV-1 ")["sha256"], "The hash must change when even one trailing space is added to the document: hash the exact rendered text."


def test_unknown_version_lists_the_known_ones():
    with pytest.raises(KeyError) as e:
        render_prompt(REG, "extract-v9", document="x")
    assert "extract-v1, extract-v2" in str(e.value), "list the known versions, sorted, so the caller can fix the typo."


def test_missing_and_extra_fields_are_named():
    with pytest.raises(ValueError, match="currency"):
        render_prompt(REG, "extract-v2", document="x")
    with pytest.raises(ValueError, match="documnet"):
        render_prompt(REG, "extract-v1", document="x", documnet="typo")
