def compact(messages, keep, max_old_chars=200):
    # TODO: shorten old tool results, keep everything else as it is, do not change `messages`
    for m in messages[:-keep]:
        if m["role"] == "tool":
            m["content"] = m["content"][:max_old_chars]
    return messages
