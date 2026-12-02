## Hint 1

A shift by up to `m` pixels: pad every side with `m` pixels of `fill`, then cut an `H x W` window whose top-left corner is drawn from
`0..2m`. Why does a corner at `(m, m)` mean "no shift"? How do you draw one corner **per image**?

## Hint 2

Draw vectors: `torch.randint(0, 2*m + 1, (N,), generator=gen)` gives one offset per image. A per-image flip is a boolean vector
`torch.rand(N, generator=gen) < p` used in `torch.where(mask[:, None, None, None], x.flip(3), x)`. For cutout, clone first, then write
the square into the clone with `out[n, :, y:y+size, x:x+size] = fill`.

## Hint 3

```text
random_shift: xp = F.pad(x, (m, m, m, m), value=fill); dy, dx = randint(0, 2m+1, (N,)) twice
              stack([xp[n, :, dy[n]:dy[n]+H, dx[n]:dx[n]+W] for n])
add_noise:    x + sigma * torch.randn(x.shape, generator=gen, dtype=x.dtype)
cutout:       out = x.clone(); ys = randint(0, H-size+1, (N,)); xs likewise; fill one square per image
compose:      def run(x, gen): for f in fns: x = f(x, gen); return x
```
