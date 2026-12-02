## Walk-through

| row | layer | shape out | why |
|---|---|---|---|
| features.0 | Conv2d(1, 6, 3) | (2, 6, 6, 6) | 6 filters; 8 - 3 + 1 = 6 without padding |
| features.1 | BatchNorm2d(6) | (2, 6, 6, 6) | normalisation never changes the shape |
| features.2 | ReLU | (2, 6, 6, 6) | element-wise |
| features.3 | MaxPool2d(2) | (2, 6, 3, 3) | 6 // 2 = 3 |
| features.4 | Conv2d(6, 12, 3, p=1, s=2) | (2, 12, 2, 2) | (3 + 2 - 2 - 1) // 2 + 1 = 2 |
| head.0 | AdaptiveAvgPool2d(1) | (2, 12, 1, 1) | one average per map |
| head.1 | Flatten | (2, 12) | 12 · 1 · 1 features per image |
| head.2 | Linear(12, 5) | (2, 5) | five class scores |

Parameters: 60 + 12 + 660 + 65 = **797** (the pooling, ReLU and Flatten layers have none; batch norm's running statistics are buffers).

## The lesson

Read a CNN as a sequence of shape changes: convolutions set the **channels** (and, with stride or no padding, the size), pooling sets the
**size**, and the global pool cuts the dependence on the size altogether, which is why the `Linear` needs only `12` inputs. The hooks are
removed at the end and the model's train/eval mode is restored, so the tool leaves no trace on the model.
