- **Iterating `model.named_modules()` while calling `setattr`**: "dictionary changed size during iteration"; wrap in `list(...)`.
- **Freezing after wrapping**: `A` and `B` are frozen too, only the head trains.
- **Forgetting the classifier**: it stays random and frozen; accuracy is chance.
- **Matching `"query" in full_name`** and calling `setattr(model, full_name, ...)`: creates a new attribute with dots in its name
  on the top model; the real layer is untouched.
- **Wrapping twice** (calling `add_lora` on a model that already has LoRA): `LoRALinear.base` is an `nn.Linear` named `base`, not
  `query`, so it is safe; but a target list containing `"base"` would wrap it again.
