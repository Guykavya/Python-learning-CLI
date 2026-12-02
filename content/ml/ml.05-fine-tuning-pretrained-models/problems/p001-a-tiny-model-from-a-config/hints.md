## Hint 1

Which call creates weights: `torch.manual_seed`, `BertConfig(...)` or `BertForSequenceClassification(cfg)`? The seed must be set right
before the one that draws random numbers.

## Hint 2

`BertForSequenceClassification(cfg)` (the class called like a function) builds the network from the configuration with fresh random
weights. `BertForSequenceClassification.from_pretrained(...)` loads a checkpoint: not what you want here.

## Hint 3

```text
torch.manual_seed(seed)
cfg = BertConfig(vocab_size=..., hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
                 intermediate_size=64, max_position_embeddings=16, num_labels=num_labels)
return BertForSequenceClassification(cfg).eval()
```
