def compact(messages, keep, max_old_chars=200):
    """What the model is shown: the last `keep` messages in full, older TOOL results cut short. Never changes `messages`."""
    cut = len(messages) - keep
    out = []
    for i, m in enumerate(messages):
        if 0 < i < cut and m["role"] == "tool" and len(m["content"]) > max_old_chars:
            m = {**m, "content": m["content"][:max_old_chars] + f"... [older result shortened from {len(m['content'])} characters]"}
        out.append(m)
    return out
