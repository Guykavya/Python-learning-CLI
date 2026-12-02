## Approach

A configuration describes the architecture; the model class turns it into modules with randomly initialised weights. Seeding the
global generator immediately before construction makes the weights a function of `seed` only. `eval()` switches dropout off.

## Code

```python
import torch
from transformers import BertConfig, BertForSequenceClassification


def tiny_classifier(vocab_size, num_labels, seed):
    torch.manual_seed(seed)
    cfg = BertConfig(vocab_size=vocab_size, hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
                     intermediate_size=64, max_position_embeddings=16, num_labels=num_labels)
    return BertForSequenceClassification(cfg).eval()
```

## Complexity

About 20,000 parameters, built in milliseconds. The import of `transformers` (several seconds) dominates.

## Another way

`AutoModelForSequenceClassification.from_config(cfg)` builds the same model from any configuration type. In the chapter's tests the
tiny model is saved with `save_pretrained(folder)`, and `from_pretrained(folder)` then loads it from disk, offline, exactly as it would
load a downloaded model.
