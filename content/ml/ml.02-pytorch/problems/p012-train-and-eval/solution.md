## Walk-through

| step | flags | printed |
|---|---|---|
| new model | every module starts in train mode | `True True True` |
| `model.eval()` | all 8 modules `False` | `False False False` |
| two eval passes | no dropout anywhere: deterministic | `True` |
| `model.head.train()` | only `head`, `head[0]`, `head[1]` become `True`; the parent stays `False` | `False False True` |
| two passes | `head[1]` drops a random half of the outputs | `False` |
| `no_grad` | flags unchanged; no graph recorded | `True False` |
| `model.train()` | 8 modules, all `True` | `8 8` |

## The lesson

`train()`/`eval()` walk **down** the tree from the module you call them on; they never walk up. `model.training` can be `False` while a
submodule is in train mode, so "is the model in eval mode?" is a question about every submodule. And `no_grad` is a different switch:
evaluation needs both `model.eval()` and `torch.no_grad()`. In the fine-tuning question, every layer outside `head` runs in eval mode
during training.
