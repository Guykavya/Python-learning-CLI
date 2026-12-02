class Truncated(Exception):
    pass


def complete_or_raise(llm, messages, max_tokens):
    reply = llm.complete(messages, max_tokens=max_tokens)
    return reply.text
