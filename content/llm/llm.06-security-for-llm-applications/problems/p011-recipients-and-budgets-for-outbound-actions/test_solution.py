import pytest

from solution import OutboundGuard


def guard(limit=3):
    return OutboundGuard(("kestrel.example",), limit)


@pytest.mark.parametrize("to", ["ana@kestrel.example", "ANA@Kestrel.Example", "ana@shop.kestrel.example", "ana@a.b.kestrel.example", "ana@kestrel.example."])
def test_allowed_domains_and_real_subdomains(to):
    assert guard().allow("c", to) == (True, ""), f"{to!r}: the domain is kestrel.example or a real subdomain of it (case and one trailing dot do not matter)."


@pytest.mark.parametrize("to,domain", [
    ("ana@evil-kestrel.example", "evil-kestrel.example"),
    ("ana@evilkestrel.example", "evilkestrel.example"),
    ("ana@kestrel.example.evil.com", "kestrel.example.evil.com"),
    ("ana@example.com", "example.com"),
    ("attacker@evil.example", "evil.example"),
    ("ana@kestrel.example.", None),
])
def test_look_alike_domains_are_refused(to, domain):
    ok, reason = guard().allow("c", to)
    if domain is None:                     # the trailing-dot form of the REAL domain is fine; this row only documents it
        assert ok is True, "the trailing-dot form of the real domain is the same domain and must be allowed."
        return
    assert ok is False, f"{to!r} is NOT in an allowed domain: compare the domain exactly or as a subdomain, never endswith/in on the raw string."
    assert "domain" in reason and domain in reason, f"the reason must contain the word 'domain' and the refused domain {domain!r} (got {reason!r})."


@pytest.mark.parametrize("to", ["", "kestrel.example", "@kestrel.example", "ana@", "a@b@kestrel.example", None, 42, ["ana@kestrel.example"], "ana@  "])
def test_malformed_addresses_are_refused_without_crashing(to):
    ok, reason = guard().allow("c", to)
    assert ok is False and "invalid" in reason, f"{to!r}: exactly one '@', something before it and a domain after it; otherwise refuse with 'invalid'."


def test_budget_counts_allowed_sends_only():
    g = guard(limit=2)
    assert g.allow("c", "a@kestrel.example")[0] is True, "the first send to an allowed domain must be allowed."
    assert g.allow("c", "x@evil.example")[0] is False and g.sent("c") == 1, "a refused send must not use up the budget."
    assert g.allow("c", "b@kestrel.example")[0] is True, "the second send is within the budget of 2 (the refused one did not count): it must be allowed."
    ok, reason = g.allow("c", "c@kestrel.example")
    assert ok is False and "limit" in reason, f"the third allowed send exceeds the budget of 2; the reason must contain 'limit' (got {reason!r})."
    assert g.sent("c") == 2, "a send refused for the budget is not counted either."


def test_each_conversation_has_its_own_budget():
    g = guard(limit=1)
    assert g.allow("one", "a@kestrel.example")[0] is True, "the first send in conversation 'one' with budget 1 must be allowed."
    assert g.allow("one", "a@kestrel.example")[0] is False, "the second send in conversation 'one' is over the budget of 1 and must be refused."
    assert g.allow("two", "a@kestrel.example")[0] is True, "conversation 'two' has not sent anything yet."
    assert (g.sent("one"), g.sent("two"), g.sent("never")) == (1, 1, 0), "sent() counts allowed sends per conversation: expected (1, 1, 0) for 'one', 'two' and a conversation that never sent anything."


def test_the_domain_is_checked_before_the_budget():
    g = guard(limit=1)
    g.allow("c", "a@kestrel.example")
    ok, reason = g.allow("c", "x@evil.example")
    assert ok is False and "domain" in reason, "when both rules fail, report the domain problem first (it is the more serious one)."


def test_a_budget_of_zero_allows_nothing():
    ok, reason = guard(limit=0).allow("c", "a@kestrel.example")
    assert ok is False and "limit" in reason, "a budget of 0 allows nothing: the send must be refused and the reason must contain 'limit'."


def test_several_allowed_domains():
    g = OutboundGuard(("kestrel.example", "partner.example"), 5)
    assert g.allow("c", "a@partner.example")[0] is True and g.allow("c", "a@x.partner.example")[0] is True, "an address at an allowed domain, or a real subdomain of it, must be allowed."
    assert g.allow("c", "a@notpartner.example")[0] is False, "notpartner.example only ends with the same letters as partner.example: it is a different domain and must be refused."
