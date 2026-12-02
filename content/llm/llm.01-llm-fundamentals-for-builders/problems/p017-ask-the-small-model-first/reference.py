def call_cost(in_tok, out_tok, price, cached_tok=0):
    rate = price.cached_input_per_m if price.cached_input_per_m is not None else price.input_per_m
    return ((in_tok - cached_tok) * price.input_per_m + cached_tok * rate + out_tok * price.output_per_m) / 1e6


def route(question, small, large, validate, price_small, price_large, max_tokens=100):
    messages = [{"role": "user", "content": question}]

    def acceptable(r):
        return r.stop_reason == "end_turn" and validate(r) is None

    r1 = small.complete(messages, max_tokens=max_tokens)
    cost = call_cost(r1.usage.input_tokens, r1.usage.output_tokens, price_small)
    if acceptable(r1):
        return {"text": r1.text, "model": "small", "cost": cost, "escalated": False, "valid": True}
    r2 = large.complete(messages, max_tokens=max_tokens)
    cost += call_cost(r2.usage.input_tokens, r2.usage.output_tokens, price_large)
    return {"text": r2.text, "model": "large", "cost": cost, "escalated": True, "valid": acceptable(r2)}
