def call_cost(in_tok, out_tok, price, cached_tok=0):
    return (in_tok * price.input_per_m + out_tok * price.output_per_m) / 1e3
