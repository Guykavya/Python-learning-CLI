# Add LoRA to BERT

Chapter section 6.3. A BERT attention layer has `nn.Linear` children named `query`, `key` and `value`
(`bert.encoder.layer.0.attention.self.query`, ...). LoRA wraps some of them in place: the model keeps its structure, but those
children become `LoRALinear` modules.

Write `add_lora(model, targets=("query", "value"), r=8, alpha=16, dropout=0.0)` (put your `LoRALinear` of p017 in the same file):

1. freeze **every** parameter of the model;
2. for every module and each of its children: if the child's **name** is in `targets` and the child is an `nn.Linear`, replace it
   (`setattr(parent, child_name, LoRALinear(child, r, alpha, dropout))`);
3. unfreeze the classification head `model.classifier` (it is new and must be trained);
4. return the same model object.

Collect the children with `list(...)` before you replace any (changing a module while iterating over it is an error).

The tests use a tiny BERT (hidden size 32, 2 layers): with `r = 4` on query and value the trainable count must be
`2 · 2 · 4 · (32 + 32) + (32 · 2 + 2) = 1090`, less than 10% of the model; the logits must not change at initialisation; and a few
training steps must change only `A`, `B` and the classifier. Use only torch and transformers (no scikit-learn, SciPy, pandas or
`datasets`).

## Example

```python
model = add_lora(tiny_bert(), targets=("query", "value"), r=4, alpha=8)
type(model.bert.encoder.layer[0].attention.self.query).__name__      # 'LoRALinear'
type(model.bert.encoder.layer[0].attention.self.key).__name__        # 'Linear'
sum(p.numel() for p in model.parameters() if p.requires_grad)          # 1090
```
