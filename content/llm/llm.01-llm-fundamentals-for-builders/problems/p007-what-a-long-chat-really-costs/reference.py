def billed_input(turns, user_tokens, reply_tokens):
    if turns < 0 or user_tokens < 0 or reply_tokens < 0:
        raise ValueError("turns and token counts must not be negative")
    u, a = user_tokens + 4, reply_tokens + 4
    return u * turns * (turns + 1) // 2 + a * turns * (turns - 1) // 2
