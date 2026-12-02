# Augmentations as tensor functions

Chapter section 6.2. An augmentation takes a batch `(N, C, H, W)` and returns a batch of the same shape and dtype, with **independent
random parameters per image**. Here every function takes a `torch.Generator` `gen` and draws all of its randomness from it
(`torch.randint(..., generator=gen)`, `torch.rand(..., generator=gen)`, `torch.randn(..., generator=gen)`), so the same seed always
gives the same result. None of them may change its input tensor.

Write in `solution.py`:

- `random_shift(x, gen, max_shift=1, fill=0.0)`: move each image by `dy, dx`, each drawn uniformly from `-max_shift..max_shift`;
  pixels that come in from outside are `fill` (pad with `fill`, then crop; **not** `torch.roll`, which wraps around).
- `random_hflip(x, gen, p=0.5)`: flip each image left-right (`flip(3)`) with probability `p`, independently.
- `add_noise(x, gen, sigma=0.3)`: add Gaussian noise with standard deviation `sigma`, in `x`'s dtype.
- `cutout(x, gen, size=2, fill=0.0)`: set one random `size x size` square per image (the same square in every channel, always fully
  inside the image) to `fill`.
- `compose(*fns)`: return a function `run(x, gen)` that applies the functions in order, passing `gen` to each. Use `lambda` or
  `functools.partial` to fix other arguments, e.g. `compose(random_shift, lambda x, g: add_noise(x, g, 0.1))`.

Use only torch (no torchvision, scikit-learn, SciPy or pandas, M1).

## Example

```python
x = torch.zeros(1, 1, 3, 3); x[0, 0, 1, 1] = 1.0              # one bright pixel in the centre
random_shift(x, torch.Generator().manual_seed(0), 1)[0, 0]
# tensor([[0., 0., 1.],
#         [0., 0., 0.],
#         [0., 0., 0.]])                                        # this draw moved it one pixel up and one right
random_hflip(torch.arange(3.0).view(1, 1, 1, 3), torch.Generator(), p=1.0)    # tensor([[[[2., 1., 0.]]]])
cutout(torch.ones(1, 1, 3, 3), torch.Generator().manual_seed(1), 2).sum()     # tensor(5.): 4 of the 9 pixels erased
```

The positions drawn depend on how and in which order you call the generator, so your shifts may differ from these; the test only checks
properties (shape, fill, range of the shift, reproducibility), never a particular draw.
