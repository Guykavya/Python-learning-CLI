## Approach

Normalise the **mode** first (`convert("RGB")`), then the **size**, then the **layout**: Pillow and NumPy are channels-last `(H, W, C)`,
PyTorch is channels-first `(C, H, W)`. The one place where the order of height and width flips is Pillow's own API, `im.size` and
`im.resize`, which use `(W, H)`; a non-square test image catches the swap.

## Code

```python
import numpy as np
import torch
from PIL import Image


def load_image(path, size):
    h, w = size
    with Image.open(path) as im:
        im = im.convert("RGB")
        if im.size != (w, h):
            im = im.resize((w, h), Image.Resampling.BILINEAR)
        a = np.asarray(im, dtype=np.uint8).copy()
    return torch.from_numpy(a).permute(2, 0, 1).float() / 255.0
```

`.copy()` gives a writable array that does not depend on the closed image (`torch.from_numpy` warns about read-only arrays).

## Complexity

O(H·W) time and memory for the decode, the resize and the conversion.

## Another way

With torchvision installed (section 6.6): `T.Compose([T.Resize((h, w)), T.ToTensor()])(Image.open(p).convert("RGB"))`. `ToTensor`
does the permute and the division by 255 for you; `Resize` takes `(h, w)`, so the order trap is Pillow's alone. For grayscale models
(the digits) use `convert("L")` and add the channel axis with `[None]`.
