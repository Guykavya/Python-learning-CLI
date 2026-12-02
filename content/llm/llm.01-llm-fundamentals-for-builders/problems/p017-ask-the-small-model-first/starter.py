def call_cost(in_tok, out_tok, price, cached_tok=0):
    return 0.0


def route(question, small, large, validate, price_small, price_large, max_tokens=100):
    reply = small.complete([{"role": "user", "content": question}], max_tokens=max_tokens)
    return {"text": reply.text, "model": "small", "cost": 0.0, "escalated": False, "valid": True}
