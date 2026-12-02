- **Tying the head after `self.apply(self._init)`**, or not at all: the initial loss is far from `ln V`, and the parameter count is
  `V·C` too high.
- **A lenient vocabulary** (`stoi.get(c, 0)`): a prompt with `é` silently becomes another character; the strictness test expects
  `ValueError`.
- **Seeding only torch**: `train` must call `seed_everything` and use a seeded generator for batches, or two runs differ.
- **Weight decay on everything**: layer-norm scales are pulled towards zero; the optimiser test checks the two groups.
- **Cached generation not refusing long texts**: positions past `block_size` do not exist; raise `ValueError` and let
  `use_cache=False` slide the window.
- **`torch.load` without `weights_only=True`**: loading a pickled file can run code; the artefact contains only tensors and plain data.
