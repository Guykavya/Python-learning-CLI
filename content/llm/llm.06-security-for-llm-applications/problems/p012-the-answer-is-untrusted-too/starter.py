import html
import re
from urllib.parse import urlparse

IMG_OR_LINK = re.compile(r"!?\[[^\]]*\]\((?P<url>[^)\s]+)[^)]*\)")


def link_allowed(url, allowed_hosts):
    # TODO: scheme http/https, no backslash, parsed hostname equal to an allowed host or a real subdomain
    return True


def sanitize_output(text, allowed_hosts):
    # TODO: replace images/links that are not allowed with "[link removed]", then escape HTML
    return text
