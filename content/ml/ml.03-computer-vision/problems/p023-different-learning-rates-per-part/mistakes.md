- **`p in head_params`** with a list of tensors: `in` compares with `==`, which compares values element-wise and raises "Boolean value of
  Tensor with more than one value is ambiguous". Use `id(p)`.
- **Generators as `"params"`** (`model.features.parameters()`): the test calls `len()`, and a generator is exhausted after one use.
- **Including frozen parameters.** The optimiser would keep moment estimates for them, and weight decay in AdamW could still change
  them if they ever got a gradient.
- **Only `model.features` as the body**: a parameter outside `features` and `head` (here `model.scale`) is then in no group and never
  trains.
- **An empty group** for a completely frozen body: harmless in some versions, an error in others; the statement says to leave it out.
