- **Copying `A` into `lora_B`** (both are "the LoRA weights"): shapes `(r, d_in)` and `(d_out, r)` only match for square layers with
  `r = d`; here the copy fails, which is the good case.
- **Forgetting `torch.no_grad()`**: `copy_` into a leaf that requires grad raises an error.
- **Looking up names on `peft_model` directly**: they start with `base_model.model.`; use `peft_model.base_model.model.get_submodule`.
- **Comparing in training mode**: dropout makes both models random; the tests call `eval()`.
- **Different `alpha`**: the same `A` and `B` then give different updates (`scaling` differs).
