from solution import count_input, estimate_tokens


def test_estimate_tokens():
    assert estimate_tokens("") == 0, "an empty text is 0 tokens."
    assert estimate_tokens("abcd") == 1 and estimate_tokens("abcde") == 2, "round UP: 5 characters need 2 tokens."


def test_the_hand_example():
    m = [{"role": "user", "content": "Hello there!"}]
    assert count_input(m) == 7, "12 characters = 3 tokens, plus 4 for the message."
    assert count_input(m, "Be brief.") == 14, "the system prompt adds its tokens (3) plus 4."


def test_empty_content_still_costs_the_framing():
    assert count_input([{"role": "user", "content": ""}]) == 4, "an empty message is 0 tokens + 4 framing."
    assert count_input([]) == 0 and count_input([], "") == 0, "no messages and no system prompt: nothing to bill."


def test_empty_or_missing_system_prompt_adds_nothing():
    m = [{"role": "user", "content": "abcd"}]
    assert count_input(m, None) == count_input(m, "") == 5, "A missing (None) or empty system prompt must add nothing: only the message (4 + 1 token of overhead) is counted."


def test_every_message_is_counted_and_the_counter_is_injected():
    msgs = [{"role": "user", "content": "one two three"}, {"role": "assistant", "content": "four five"}, {"role": "user", "content": "six"}]
    words = lambda t: len(t.split())
    assert count_input(msgs, counter=words) == (3 + 4) + (2 + 4) + (1 + 4), "use the counter you were given for the contents and for the system prompt."
    assert count_input(msgs, "alpha beta", counter=words) == 7 + 6 + 5 + (2 + 4), "The system prompt counts with the same injected counter plus the per-message overhead: 2 words + 4 for the system prompt, then each message."
