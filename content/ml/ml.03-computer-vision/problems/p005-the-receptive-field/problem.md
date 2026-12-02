# The receptive field

Chapter section 2.4. The **receptive field** of an output unit is the width of the input region that can influence it. Going through the
layers one by one, with `jump` = the distance between neighbouring units measured in input pixels (start: `rf = 1`, `jump = 1`):

```
rf_new   = rf + (k_eff - 1) * jump
jump_new = jump * stride
```

For an ordinary kernel `k_eff = k`. A **dilated** kernel (`dilation = d`) spreads its `k` taps `d` pixels apart, so it spans
`k_eff = d·(k - 1) + 1` pixels.

Write `receptive_field_formula(layers)` in `solution.py`. `layers` is a list of tuples, one per layer, either `(k, stride)` or
`(k, stride, dilation)`; a pooling layer is just `(k, stride)` too. Return the receptive field as an `int`; an empty list gives `1`.

The test does not trust a table of answers: it builds each stack as real `Conv2d` layers (average pooling is a conv with equal weights),
backpropagates from the centre output unit to the input, and measures the width of the input region with a non-zero gradient, exactly as
the chapter's `receptive_field_measured` does. Your formula must agree with that measurement on every stack.

## Example

```python
receptive_field_formula([(3, 1), (3, 1)])                      # 5
receptive_field_formula([(3, 1), (2, 2), (3, 1)])              # 8  (3x3, avgpool 2, 3x3)
receptive_field_formula([(3, 2), (3, 2), (3, 1)])              # 15
receptive_field_formula([(3, 1, 2)])                           # 5  (one 3x3 kernel with dilation 2)
receptive_field_formula([])                                    # 1
```

Use plain Python; no import is needed.
