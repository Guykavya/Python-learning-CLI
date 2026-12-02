# Our LoRA against `peft`

Chapter section 6.3. The chapter checked its hand-written LoRA against the `peft` library by comparing trainable counts (33,282 both).
Here you go further: copy your `A` and `B` into the `peft` model and show that the two compute **the same logits**.

In `peft`, every wrapped layer keeps the original as `base_layer` and adds two `nn.Linear` modules without bias in dictionaries keyed
by adapter name (`"default"`): `lora_A["default"].weight` has shape `(r, d_in)` (your `A`), `lora_B["default"].weight` shape
`(d_out, r)` (your `B`), and `scaling["default"]` is `alpha / r`. The peft model reaches the original model as
`peft_model.base_model.model`, so your layer `bert.encoder.layer.0.attention.self.query` is
`peft_model.base_model.model.get_submodule("bert.encoder.layer.0.attention.self.query")` there.

Your `solution.py` already contains `LoRALinear` and `add_lora` (p017, p018). Write:

1. `peft_lora(model, r, alpha)`: return `get_peft_model(model, LoraConfig(r=r, lora_alpha=alpha, target_modules=["query", "value"],
   lora_dropout=0.0, task_type="SEQ_CLS"))` (`from peft import LoraConfig, get_peft_model`);
2. `copy_into_peft(ours, peft_model)`: for every `LoRALinear` in `ours` (found with `named_modules()`), copy its `A` and `B` into the
   peft layer with the same name, under `torch.no_grad()`. Return the number of layers copied.

The tests build one tiny BERT, give one copy to `add_lora` and one to `peft_lora` (same `r`, `alpha`), and check: the same trainable
count (LoRA matrices **and** the classifier: `peft` trains the head too for `SEQ_CLS`); the same scale; and, after giving your `B`
random values and copying, the same logits (`atol=1e-5`). This is the only problem that imports
`peft`. Use only torch, transformers and peft (no scikit-learn, SciPy, pandas or `datasets`).

## Example

```python
ours = add_lora(copy.deepcopy(base), r=4, alpha=8)
pm = peft_lora(copy.deepcopy(base), r=4, alpha=8)
copy_into_peft(ours, pm)                  # 4  (query and value in 2 layers)
```
