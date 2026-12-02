## Approach

Everything the service needs lives in one folder: weights, tokeniser, configuration (labels, maximum length), metrics and versions.
Loading uses the same `from_pretrained` you would use for a Hub model, pointed at a local folder. Prediction validates the input,
tokenises with truncation (the model has a fixed number of positions) and padding with the mask, and returns plain Python values.

## Code

```python
import json
import platform
from pathlib import Path

import torch
import torch.nn.functional as F
import transformers
from transformers import AutoModelForSequenceClassification, AutoTokenizer


def save_artifact(directory, model, tokenizer, cfg, metrics):
    """Model + tokeniser (save_pretrained) and ftclf.json with the configuration, metrics and library versions."""
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(d)
    tokenizer.save_pretrained(d)
    meta = {"config": dict(cfg), "metrics": metrics,
            "versions": {"python": platform.python_version(), "torch": torch.__version__,
                         "transformers": transformers.__version__}}
    (d / "ftclf.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


class Classifier:
    """Loads an artefact folder and classifies texts. Validates its input."""
    MAX_CHARS = 5000

    def __init__(self, directory):
        d = Path(directory)
        meta = json.loads((d / "ftclf.json").read_text(encoding="utf-8"))
        self.labels, self.max_len = list(meta["config"]["labels"]), meta["config"]["max_len"]
        self.tokenizer = AutoTokenizer.from_pretrained(d)
        self.model = AutoModelForSequenceClassification.from_pretrained(d)
        self.model.eval()

    def predict(self, texts):
        if isinstance(texts, str):
            texts = [texts]
        if not isinstance(texts, (list, tuple)) or not texts:
            raise ValueError("texts must be a string or a non-empty list of strings")
        for t in texts:
            if not isinstance(t, str):
                raise ValueError(f"every text must be a string, got {type(t).__name__}")
            if not t.strip():
                raise ValueError("empty text")
            if len(t) > self.MAX_CHARS:
                raise ValueError(f"text of {len(t)} characters exceeds the limit of {self.MAX_CHARS}")
        enc = self.tokenizer(list(texts), padding=True, truncation=True, max_length=self.max_len, return_tensors="pt")
        with torch.no_grad():
            probs = F.softmax(self.model(input_ids=enc["input_ids"], attention_mask=enc["attention_mask"]).logits, dim=1)
        return [{"label": self.labels[int(p.argmax())], "confidence": float(p.max()), "probs": p.tolist()} for p in probs]
```

## Complexity

Loading is dominated by reading the weights; one prediction is one forward pass over a `(B, L)` batch, `L ≤ max_len`.

## Another way

The chapter's `Classifier` (9.2) reuses the module's `encode` and `predict_proba` with dynamic padding in batches of 128, flags
truncated texts, and merges a LoRA adapter before saving (`merge_and_unload`) so the artefact needs no `peft` to serve. For a model
behind an HTTP API, wrap `Classifier` in a FastAPI route (swe track) and load it once at start-up, never per request.
