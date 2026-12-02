class Truncated(Exception):
    """The reply was cut off by max_tokens."""


def complete_or_raise(llm, messages, max_tokens):
    reply = llm.complete(messages, max_tokens=max_tokens)
    if reply.stop_reason != "end_turn":
        raise Truncated(f"reply cut off at max_tokens={max_tokens}")
    return reply.text
