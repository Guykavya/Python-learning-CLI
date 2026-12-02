def _marker(cut):
    return f"\n[... {cut} characters omitted ...]\n"


def truncate(text, limit=2000):
    """Keep the beginning and the end of a long tool result; the whole result is at most `limit` characters."""
    if len(text) <= limit:
        return text
    cut = len(text) - limit
    for _ in range(5):                       # the marker's length depends on the number in it: settle it
        keep = limit - len(_marker(cut))
        new_cut = len(text) - keep
        if new_cut == cut:
            break
        cut = new_cut
    keep = limit - len(_marker(cut))
    if keep < 2:
        return text[:limit]
    head, tail = (keep + 1) // 2, keep // 2
    return text[:head] + _marker(len(text) - head - tail) + text[len(text) - tail:]
