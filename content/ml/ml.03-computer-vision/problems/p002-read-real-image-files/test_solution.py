import numpy as np
import torch
from PIL import Image

from solution import load_image

RNG = np.random.default_rng(0)
GREY = RNG.integers(0, 256, size=(8, 6), dtype=np.uint8)                 # 8 rows, 6 columns: NOT square on purpose
RGB = RNG.integers(0, 256, size=(5, 7, 3), dtype=np.uint8)


def check_basic(x, h, w):
    assert isinstance(x, torch.Tensor), f"load_image must return a torch tensor, got {type(x).__name__}."
    assert tuple(x.shape) == (3, h, w), f"expected shape (3, {h}, {w}) = (C, height, width), got {tuple(x.shape)}."
    assert x.dtype == torch.float32, f"expected float32, got {x.dtype}."
    assert 0.0 <= x.min().item() and x.max().item() <= 1.0, "values must be in [0, 1]: divide by 255."


def test_grey_file_round_trip(tmp_path):
    p = tmp_path / "grey.png"
    Image.fromarray(GREY, mode="L").save(p)
    x = load_image(p, (8, 6))
    check_basic(x, 8, 6)
    want = torch.tensor(GREY / 255.0, dtype=torch.float32)
    for c in range(3):
        assert torch.allclose(x[c], want, atol=1e-6), (
            f"channel {c} of a grey image must equal the grey values / 255 (PNG is lossless). "
            "Did you swap height and width, or resize an image that already had the right size?")


def test_rgb_channel_order(tmp_path):
    p = tmp_path / "colour.png"
    Image.fromarray(RGB, mode="RGB").save(p)
    x = load_image(str(p), (5, 7))
    check_basic(x, 5, 7)
    for c, name in enumerate("red green blue".split()):
        want = torch.tensor(RGB[:, :, c] / 255.0, dtype=torch.float32)
        assert torch.allclose(x[c], want, atol=1e-6), (
            f"channel {c} must be the {name} channel of the file. Use permute(2, 0, 1), not reshape.")


def test_rgba_and_palette_files_become_three_channels(tmp_path):
    rgba = np.dstack([RGB, np.full((5, 7), 128, np.uint8)])
    Image.fromarray(rgba, mode="RGBA").save(tmp_path / "alpha.png")
    x = load_image(tmp_path / "alpha.png", (5, 7))
    check_basic(x, 5, 7)
    assert torch.allclose(x, torch.tensor(RGB / 255.0, dtype=torch.float32).permute(2, 0, 1), atol=1e-6), (
        "an RGBA file must keep its R, G, B values and drop the alpha channel: convert('RGB').")
    Image.fromarray(RGB, mode="RGB").convert("P").save(tmp_path / "palette.png")
    x = load_image(tmp_path / "palette.png", (5, 7))
    check_basic(x, 5, 7)


def test_resize_uses_height_width_order(tmp_path):
    p = tmp_path / "grey.png"
    Image.fromarray(GREY, mode="L").save(p)
    x = load_image(p, (4, 12))
    check_basic(x, 4, 12)
    want = np.asarray(Image.fromarray(GREY, mode="L").convert("RGB").resize((12, 4), Image.Resampling.BILINEAR))
    want = torch.tensor(want / 255.0, dtype=torch.float32).permute(2, 0, 1)
    assert torch.allclose(x, want, atol=1e-6), (
        "after resizing to (height, width) = (4, 12) the values should equal Pillow's BILINEAR resize. Pillow's resize takes "
        "(width, height), so call im.resize((12, 4), ...).")


def test_constant_image_stays_constant_after_resize(tmp_path):
    p = tmp_path / "flat.png"
    Image.fromarray(np.full((10, 10, 3), (255, 0, 51), np.uint8), mode="RGB").save(p)
    x = load_image(p, (3, 5))
    check_basic(x, 3, 5)
    assert torch.allclose(x[:, 1, 2], torch.tensor([1.0, 0.0, 0.2]), atol=1e-6), "a single-colour image must keep its colour after resizing."
