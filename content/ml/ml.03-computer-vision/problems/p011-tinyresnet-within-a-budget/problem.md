# TinyResNet within a budget

Chapter sections 4.1, 4.3 and 4.5. Put the pieces together: a stem convolution, residual blocks, a down-sampling block, global average
pooling and a linear head, all under a **parameter budget of 20,000**.

Write in `solution.py`:

- `ResBlock(c_in, c_out, stride=1)` as in the chapter (p009): `relu(shortcut(x) + f(x))`, `f` = conv3x3 (stride) → BN → ReLU → conv3x3
  → BN, convolutions without bias, a `1x1` conv + BN projection as the shortcut when the shape changes.
- `TinyResNet(n_classes=10, widths=(16, 32), blocks_per_stage=1)` with attributes `features` and `head`:
  - `features`: a stem `Conv2d(1, w1, 3, padding=1, bias=False)` → `BatchNorm2d` → `ReLU`; then `blocks_per_stage` blocks
    `ResBlock(w1, w1)`; then one `ResBlock(w1, w2, stride=2)` followed by `blocks_per_stage - 1` blocks `ResBlock(w2, w2)`.
  - `head`: `AdaptiveAvgPool2d(1)` → `Flatten` → `Linear(w2, n_classes)`, so the network accepts any image size.
- `TinyResNet()` must have **at most 20,000** parameters.

What the test checks: output `(N, n_classes)` for `(N, 1, 8, 8)` **and** `(N, 1, 16, 16)` inputs; the budget; at least two `ResBlock`s,
one of them down-sampling with stride 2; `blocks_per_stage=2` adds blocks. Then it trains `TinyResNet()` with **its own loop** (Adam,
lr 3e-3, 150 steps of 32 random training images, inputs standardised with the training mean and std) on the 8x8 digits
(`fixtures/digits.npz`, 1,400 training and 397 test images) for three seeds and expects test accuracy **≥ 0.85** each time.

Use only torch (no scikit-learn, SciPy or pandas: next to torch they exceed the 1 GiB memory cap, M1).

## Example

```python
m = TinyResNet()
m(torch.randn(2, 1, 8, 8)).shape                          # torch.Size([2, 10])
m(torch.randn(2, 1, 16, 16)).shape                        # torch.Size([2, 10])
sum(p.numel() for p in m.parameters())                    # 19706
sum(p.numel() for p in TinyResNet(blocks_per_stage=2).parameters())   # 42938, over budget
```

The chapter's layout reached a test accuracy of 0.97 to 0.98 in this training run (measured on seeds 0, 1 and 2 while writing the
problem), so 0.85 leaves room for a different but sensible design.
