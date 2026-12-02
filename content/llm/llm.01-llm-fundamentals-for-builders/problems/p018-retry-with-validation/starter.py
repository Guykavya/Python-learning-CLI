def checked_call(llm, messages, validate, tries=3, max_tokens=100):
    reply = llm.complete(list(messages), max_tokens=max_tokens)
    return reply, 1, reply.usage.input_tokens
