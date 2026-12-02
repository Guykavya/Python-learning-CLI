import pytest
import torch

from solution import add_noise, compose, cutout, random_hflip, random_shift


def gen(seed=0):
    return torch.Generator().manual_seed(seed)


def batch(n=16, c=3, h=6, w=6, seed=0, dtype=torch.float32):
    return torch.randn(n, c, h, w, generator=gen(seed), dtype=dtype)


AUGS = {
    "random_shift": lambda x, g: random_shift(x, g, 1),
    "random_hflip": lambda x, g: random_hflip(x, g, 0.5),
    "add_noise": lambda x, g: add_noise(x, g, 0.3),
    "cutout": lambda x, g: cutout(x, g, 2),
}


@pytest.mark.parametrize("name", list(AUGS))
def test_shape_dtype_input_untouched_and_reproducible(name):
    f = AUGS[name]
    for dtype in (torch.float32, torch.float64):
        x = batch(dtype=dtype)
        keep = x.clone()
        a = f(x, gen(5))
        assert tuple(a.shape) == tuple(x.shape), f"{name} must keep the shape {tuple(x.shape)}, got {tuple(a.shape)}."
        assert a.dtype == dtype, f"{name} must keep the dtype {dtype}, got {a.dtype}."
        assert torch.equal(x, keep), f"{name} must not modify its input; work on a new tensor or a clone."
        assert torch.equal(a, f(x, gen(5))), f"{name}: the same generator seed must give the same output. Pass generator=gen to every draw."
        assert not torch.equal(a, x), f"{name} returned the input unchanged."


def test_shift_fills_with_the_fill_value_and_keeps_values():
    x = torch.ones(300, 1, 5, 5)
    out = random_shift(x, gen(1), 1)
    zeros = (out == 0).flatten(1).sum(1).tolist()
    assert set(zeros) <= {0, 5, 9}, (
        f"a shift by up to 1 pixel of an all-ones 5x5 image leaves 0, 5 or 9 fill pixels, found counts {sorted(set(zeros))}. "
        "Pad with `fill` and crop; torch.roll wraps around and leaves no zeros.")
    assert set(zeros) == {0, 5, 9}, f"over 300 images every kind of shift should occur (no shift, one axis, both axes), got {sorted(set(zeros))}."
    assert set(out.unique().tolist()) <= {0.0, 1.0}, "a shift moves pixels; it must not change their values."
    out = random_shift(x, gen(1), 1, fill=-0.5)
    assert (out == -0.5).any() and set(out.unique().tolist()) <= {-0.5, 1.0}, "with fill=-0.5 the new pixels must be -0.5."


def test_shift_moves_a_pixel_by_at_most_max_shift_independently_per_image():
    x = torch.zeros(500, 1, 7, 7)
    x[:, :, 3, 3] = 1.0
    out = random_shift(x, gen(2), 2)
    offsets = set()
    for img in out[:, 0]:
        pos = (img == 1.0).nonzero().tolist()
        assert len(pos) == 1, "the bright centre pixel must survive a shift of at most 2 pixels in a 7x7 image, exactly once."
        dy, dx = pos[0][0] - 3, pos[0][1] - 3
        assert abs(dy) <= 2 and abs(dx) <= 2, f"a shift of ({dy}, {dx}) is larger than max_shift=2."
        offsets.add((dy, dx))
    assert len(offsets) == 25, (
        f"with max_shift=2 each image should get its own (dy, dx) from -2..2, so all 25 combinations appear in 500 images; "
        f"saw {len(offsets)}. Draw one offset per image, including the extremes.")
    assert torch.equal(random_shift(x[:4], gen(0), 0), x[:4]), "max_shift=0 must leave the images unchanged."


def test_hflip_probability_and_per_image_choice():
    x = batch(400, 1, 4, 5, seed=3)
    assert torch.equal(random_hflip(x, gen(), 1.0), x.flip(3)), "p=1 must flip every image left-right: flip(3)."
    assert torch.equal(random_hflip(x, gen(), 0.0), x), "p=0 must leave every image unchanged."
    out = random_hflip(x, gen(4), 0.5)
    flipped = [torch.equal(o, xi.flip(2)) for o, xi in zip(out, x)]
    same = [torch.equal(o, xi) for o, xi in zip(out, x)]
    assert all(f or s for f, s in zip(flipped, same)), "each image must be either unchanged or flipped left-right (dimension 3 of the batch)."
    frac = sum(flipped) / len(x)
    assert 0.35 <= frac <= 0.65, f"with p=0.5 about half of 400 images should be flipped, got {frac:.2f}. Decide per image."


def test_noise_has_the_requested_size():
    z = torch.zeros(20000, 1, 1, 1)
    assert torch.equal(add_noise(z, gen(), 0.0), z), "sigma=0 must add nothing."
    n = add_noise(z, gen(6), 0.5)
    assert 0.45 <= n.std().item() <= 0.55, f"the noise std should be sigma=0.5, got {n.std().item():.3f}."
    assert abs(n.mean().item()) < 0.02, f"the noise should have mean 0, got {n.mean().item():.3f}."


def test_cutout_erases_one_square_per_image_in_all_channels():
    x = torch.ones(200, 3, 6, 6)
    out = cutout(x, gen(7), 3)
    corners = set()
    for img in out:
        mask = img == 0
        assert torch.equal(mask[0], mask[1]) and torch.equal(mask[0], mask[2]), "the same square must be erased in every channel."
        cells = mask[0].nonzero()
        assert len(cells) == 9, f"cutout with size=3 must erase exactly 9 pixels per channel (fully inside the image), erased {len(cells)}."
        (r0, c0), (r1, c1) = cells.min(0).values.tolist(), cells.max(0).values.tolist()
        assert r1 - r0 == 2 and c1 - c0 == 2, "the erased pixels must form one 3x3 square."
        corners.add((r0, c0))
    assert len(corners) == 16, f"over 200 images all 16 possible corners of a 3x3 square in a 6x6 image should appear, saw {len(corners)}."
    assert (cutout(x[:5], gen(), 2, fill=-1.0) == -1.0).sum().item() == 5 * 3 * 4, "fill=-1.0 must be the value written into the square."


def test_compose_applies_in_order_and_passes_the_generator():
    x = torch.ones(2, 1, 2, 2)
    assert torch.equal(compose(lambda t, g: t + 1, lambda t, g: t * 2)(x, gen()), torch.full_like(x, 4.0)), "compose(f, g) must apply f first, then g: (1 + 1) * 2 = 4."
    assert torch.equal(compose(lambda t, g: t * 2, lambda t, g: t + 1)(x, gen()), torch.full_like(x, 3.0)), "compose(g, f) applies g first: 1 * 2 + 1 = 3."
    assert torch.equal(compose()(x, gen()), x), "compose() with no functions is the identity."
    seen = []
    compose(lambda t, g: seen.append(g) or t)(x, gen())
    assert len(seen) == 1 and isinstance(seen[0], torch.Generator), "compose must pass the generator to each function."
    y = batch(8, seed=9)
    pipe = compose(lambda t, g: random_shift(t, g, 1), lambda t, g: add_noise(t, g, 0.1))
    assert torch.equal(pipe(y, gen(3)), pipe(y, gen(3))), "a composed pipeline with the same seed must be reproducible."
