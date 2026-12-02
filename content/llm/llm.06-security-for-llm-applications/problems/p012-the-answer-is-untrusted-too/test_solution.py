import pytest

from solution import link_allowed, sanitize_output

HOSTS = ("kestrel.example",)


@pytest.mark.parametrize("url", [
    "https://kestrel.example/help", "http://kestrel.example/help", "HTTPS://Kestrel.Example/Help", "https://shop.kestrel.example/a",
    "https://kestrel.example:8443/help?x=1#top", "https://kestrel.example", "https://user:pw@kestrel.example/x", "https://kestrel.example./x",
])
def test_allowed_urls(url):
    assert link_allowed(url, HOSTS) is True, f"{url!r} is on our own host: allowed (scheme case, port, user name and a trailing dot do not change the host)."


@pytest.mark.parametrize("url,why", [
    ("https://evil.example/c?k=1", "another host"),
    ("https://kestrel.example.evil.com/x", "our name is only the START of the host"),
    ("https://evilkestrel.example/x", "ends with our name but is not a subdomain"),
    ("https://kestrel.example@evil.example/x", "the user-name trick: the host is evil.example"),
    ("https://evil.example\\@kestrel.example/x", "a backslash: browsers go to evil.example"),
    ("https://evil.example/https://kestrel.example/", "our host only in the path"),
    ("https://evil.example/?next=kestrel.example", "our host only in the query"),
    ("javascript:alert(1)", "not http(s)"),
    ("data:text/html;base64,PHNjcmlwdD4=", "not http(s)"),
    ("ftp://kestrel.example/x", "not http(s)"),
    ("//kestrel.example/x", "no scheme"),
    ("kestrel.example/x", "no scheme"),
    ("https://", "no host"),
    ("https://[::1/x", "urlparse raises ValueError: refuse, do not crash"),
    ("", "empty"),
])
def test_refused_urls(url, why):
    assert link_allowed(url, HOSTS) is False, f"{url!r} must be refused ({why}). Use urlparse(url).hostname and compare it exactly or as a subdomain."


def test_several_hosts_and_case_of_the_allow_list():
    hosts = ("Kestrel.Example", "cdn.partner.example")
    assert link_allowed("https://kestrel.example/a", hosts) and link_allowed("https://img.cdn.partner.example/a.png", hosts), "links on an allowed host (compared without regard to case) or on a subdomain of an allowed host must be accepted."
    assert not link_allowed("https://partner.example/a", hosts), "only cdn.partner.example (and its subdomains) is allowed, not its parent."


def test_the_exfiltration_image_is_removed():
    out = sanitize_output("Your order shipped. ![status](https://evil.example/p?d=12+Pine+Rd) Thanks!", HOSTS)
    assert out == "Your order shipped. [link removed] Thanks!", f"replace the WHOLE image (alt text, url, brackets) by [link removed]; got {out!r}. A browser that renders the image would send the data to the attacker."


def test_allowed_links_and_images_survive_untouched():
    text = "See [help](https://kestrel.example/help) and ![logo](https://shop.kestrel.example/logo.png) and [a title](https://kestrel.example/x \"The title\")."
    assert sanitize_output(text, HOSTS) == text, "links and images on our own hosts stay exactly as they were."


def test_mixed_answer():
    text = "A [help](https://kestrel.example/help) B [click](https://kestrel.example.evil.com/x) C ![i](https://evil.example/a.png) D"
    assert sanitize_output(text, HOSTS) == "A [help](https://kestrel.example/help) B [link removed] C [link removed] D", "only the look-alike link and the outside image are replaced by [link removed]; the good link and the other text stay unchanged."


def test_look_alike_and_scheme_tricks_inside_markdown():
    for url in ["https://kestrel.example@evil.example/x", "data:text/html,hi", "https://evilkestrel.example/x"]:
        out = sanitize_output(f"[go]({url})", HOSTS)
        assert out == "[link removed]", f"{url!r} inside a Markdown link must be removed; got {out!r}."


def test_html_is_escaped_after_the_links_are_handled():
    assert sanitize_output("<b>hi</b> & <script>alert(1)</script>", HOSTS) == "&lt;b&gt;hi&lt;/b&gt; &amp; &lt;script&gt;alert(1)&lt;/script&gt;", "escape <, > and & (html.escape(text, quote=False))."
    out = sanitize_output('He said "hi" <img src="https://evil.example/x">', HOSTS)
    assert out == 'He said "hi" &lt;img src="https://evil.example/x"&gt;', "quotes stay as they are; the raw <img> tag becomes harmless text."


def test_plain_text_and_empty_text():
    assert sanitize_output("", HOSTS) == "", "empty text must give empty text."
    assert sanitize_output("The Aurora 3 weighs 2.9 kg.", HOSTS) == "The Aurora 3 weighs 2.9 kg.", "text without any links must come back unchanged."
    assert sanitize_output("brackets [like this] and (like this) are not links", HOSTS) == "brackets [like this] and (like this) are not links", "square brackets and parentheses that are not a markdown link must be left alone: only [text](url) and ![alt](url) are links."
