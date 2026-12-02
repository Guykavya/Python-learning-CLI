def call_cost(in_tok, out_tok, price, cached_tok=0):
    if in_tok < 0 or out_tok < 0 or cached_tok < 0 or cached_tok > in_tok:
        raise ValueError("token counts must be non-negative and cached_tok must not exceed in_tok")
    rate = price.cached_input_per_m if price.cached_input_per_m is not None else price.input_per_m
    return ((in_tok - cached_tok) * price.input_per_m + cached_tok * rate + out_tok * price.output_per_m) / 1e6
