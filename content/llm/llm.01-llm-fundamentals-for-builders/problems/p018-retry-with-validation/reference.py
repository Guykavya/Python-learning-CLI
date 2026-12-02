def checked_call(llm, messages, validate, tries=3, max_tokens=100):
    msgs, billed = list(messages), 0
    for attempt in range(1, tries + 1):
        reply = llm.complete(msgs, max_tokens=max_tokens)
        billed += reply.usage.input_tokens
        problem = "the reply was cut off (max_tokens)" if reply.stop_reason != "end_turn" else validate(reply)
        if problem is None:
            return reply, attempt, billed
        msgs = msgs + [{"role": "assistant", "content": reply.text},
                       {"role": "user", "content": f"That was invalid: {problem}. Reply with valid JSON only."}]
    return None, tries, billed
