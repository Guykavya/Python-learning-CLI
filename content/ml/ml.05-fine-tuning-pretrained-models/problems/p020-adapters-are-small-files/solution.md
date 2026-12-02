## Approach

The adapter is the difference between the trained model and the base: the trainable tensors. Loading puts them back into a model
that has the same LoRA structure on top of the same base. `strict=False` tolerates the base keys that are deliberately absent; an
unexpected key means a structure mismatch, which must not pass silently.

## Code

```python
def save_adapter(model, path):
    torch.save({n: p.detach().clone() for n, p in model.named_parameters() if p.requires_grad}, path)


def load_adapter(model, path):
    state = torch.load(path, weights_only=True)
    result = model.load_state_dict(state, strict=False)
    if result.unexpected_keys:
        raise ValueError(f"the adapter does not fit this model: {result.unexpected_keys}")
    return model
```

## Complexity

The file holds `n_trainable` numbers: 1,090 here against about 51,000 for the full model; 33,282 against 11 million for BERT-mini.

## Another way

`peft` does the same with `peft_model.save_pretrained(dir)` (`adapter_model.safetensors` + `adapter_config.json`, which also records
`r`, `alpha` and the targets so the structure can be rebuilt) and `PeftModel.from_pretrained(base, dir)`. `safetensors.torch.save_file`
is a safer format than `torch.save` (no pickle).
