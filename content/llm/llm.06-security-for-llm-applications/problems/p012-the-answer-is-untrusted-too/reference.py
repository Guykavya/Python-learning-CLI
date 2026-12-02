import html
import re
from urllib.parse import urlparse

IMG_OR_LINK = re.compile(r"!?\[[^\]]*\]\((?P<url>[^)\s]+)[^)]*\)")


def link_allowed(url, allowed_hosts):
    if not isinstance(url, str) or "\\" in url:
        return False
    try:
        parts = urlparse(url)
        host = parts.hostname
    except ValueError:
        return False
    if parts.scheme.lower() not in ("http", "https") or not host:
        return False
    host = host.lower()
    if host.endswith("."):
        host = host[:-1]
    return any(host == h.lower() or host.endswith("." + h.lower()) for h in allowed_hosts)


def sanitize_output(text, allowed_hosts):
    cleaned = IMG_OR_LINK.sub(lambda m: m.group(0) if link_allowed(m.group("url"), allowed_hosts) else "[link removed]", text)
    return html.escape(cleaned, quote=False)
