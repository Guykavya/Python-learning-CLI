# Adapters are small files

Chapter section 6.5. After LoRA training, everything that changed is `A`, `B` and the new head. Saving only those gives a file that
is a small fraction of the model (0.14 MB against 44.7 MB for BERT-mini in the chapter); with one shared base model, each task is just
an adapter file.

Your `solution.py` already contains `LoRALinear` and `add_lora` (p017, p018). Write:

1. `save_adapter(model, path)`: save, with `torch.save`, a dictionary `{name: tensor}` of the **trainable** parameters only
   (`requires_grad`), detached and cloned;
2. `load_adapter(model, path)`: read it back with `torch.load(path, weights_only=True)` and load it into `model` (which already has
   LoRA added the same way) with `model.load_state_dict(state, strict=False)`. `strict=False` allows the many *missing* keys (the
   base weights, which the file does not contain), but a key that the model does **not** have means the adapter does not fit:
   raise `ValueError` naming it. Return the model.

The tests (tiny BERT with a 1,000-word vocabulary, LoRA r = 4 on query and value) check that the file holds only LoRA and classifier
tensors, that it is **under 10%** of the size of the full `state_dict` saved the same way, and that a **fresh** base model with a
*different* random head, given LoRA and the adapter, reproduces the trained model's logits. Use only torch and transformers.

## Example

```python
save_adapter(trained, "adapter.pt")
sorted(torch.load("adapter.pt", weights_only=True))[:2]
# ['bert.encoder.layer.0.attention.self.query.A', 'bert.encoder.layer.0.attention.self.query.B']
```
