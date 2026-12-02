# Trainable parameters by hand

Chapter sections 1.1, 5.5, 6.2 and 6.4. Knowing where the parameters of a transformer live tells you what each kind of fine-tuning
costs. A `BertForSequenceClassification` with hidden size `C`, vocabulary `V`, `P` positions, intermediate size `I`, `N` layers and
`K` labels contains (every `Linear(a, b)` has an `a × b` weight and `b` biases; every LayerNorm a weight and a bias of size `C`):

- `bert.embeddings`: word embeddings `(V, C)`, position embeddings `(P, C)`, token-type embeddings `(2, C)`, one LayerNorm;
- each `bert.encoder.layer.k`: `query`, `key`, `value` and `attention.output.dense`, each `Linear(C, C)`; a LayerNorm;
  `intermediate.dense` `Linear(C, I)`; `output.dense` `Linear(I, C)`; a LayerNorm;
- `bert.pooler.dense` `Linear(C, C)`; `classifier` `Linear(C, K)`.

LoRA with rank `r` on a `Linear(d_in, d_out)` adds `A` `(r, d_in)` and `B` `(d_out, r)`: `r · (d_in + d_out)` parameters.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
from transformers import BertConfig, BertForSequenceClassification

cfg = BertConfig(vocab_size=20, hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
                 intermediate_size=64, max_position_embeddings=16, num_labels=2)
model = BertForSequenceClassification(cfg)


def count(part):
    return sum(p.numel() for n, p in model.named_parameters() if part in n)


print("embeddings", count("embeddings"))
print("layer 0", count("layer.0."))
print("pooler", count("pooler"))
print("classifier", count("classifier"))
total = count("")
print("total", total)
print("head (pooler + classifier)", count("pooler") + count("classifier"))
r, d = 4, cfg.hidden_size
lora = 2 * cfg.num_hidden_layers * r * (d + d)       # query and value in every layer
print("lora", lora)
print("lora + classifier", lora + count("classifier"))
print(f"lora share {100 * lora / total:.2f}%")
```

## Example

For one `Linear(32, 32)`: `32 · 32 + 32 = 1056` parameters. LoRA with `r = 4` on it: `4 · (32 + 32) = 256`.

## After you answer

Which part holds most of BERT-mini's 11 million parameters (`V = 30,522`, `C = 256`), and why does that make "freeze the embeddings"
so effective (chapter 5.5)?
