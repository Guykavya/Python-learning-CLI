## Hint 1

For parameters you do not need to know the layer types: the model already knows its parameters. What does `model.parameters()` give you,
and how do you count the numbers in a tensor?

## Hint 2

For MACs, walk through the layers in order and keep a variable `shape` that describes what the **next** layer will receive. Which layers
change that shape? Which ones add to the total?

## Hint 3

```text
count_params: sum(p.numel() for p in model.parameters())
count_macs:   total = 0; shape = input_shape
              for each layer:
                  Linear  -> total += in * out;  shape = (out,)
                  Conv2d  -> out_h, out_w from the formula; total += out_h*out_w*out_c*in_c*kh*kw; shape = (out_c, out_h, out_w)
                  MaxPool2d(k) -> shape = (c, h // k, w // k)
                  Flatten -> shape = (product of the shape,)
```
