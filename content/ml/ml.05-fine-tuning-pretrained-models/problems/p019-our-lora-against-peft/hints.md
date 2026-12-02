## Hint 1

Print `[n for n, p in pm.named_parameters() if p.requires_grad]`. Which names correspond to your `A` and `B`? What prefix does every
name have?

## Hint 2

`named_modules()` of your model gives names like `bert.encoder.layer.0.attention.self.query`. `get_submodule(name)` on
`pm.base_model.model` returns the peft layer with the same name, whose `lora_A` and `lora_B` are `ModuleDict`s.

## Hint 3

```text
with torch.no_grad():
    for name, mod in ours.named_modules():
        if isinstance(mod, LoRALinear):
            layer = peft_model.base_model.model.get_submodule(name)
            layer.lora_A["default"].weight.copy_(mod.A); layer.lora_B["default"].weight.copy_(mod.B); count += 1
```
