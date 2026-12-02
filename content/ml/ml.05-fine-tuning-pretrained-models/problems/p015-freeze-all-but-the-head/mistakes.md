- **`for p in model.parameters(): p.requires_grad = False`** then forgetting to unfreeze the head: nothing trains, the loss stays at
  `ln 2`.
- **`n_trainable` counting tensors** (`len(...)`) instead of elements.
- **Passing `model.parameters()` to AdamW**: frozen tensors in the optimiser; harmless for the gradient step, but it hides mistakes
  and wastes memory in larger models.
- **Matching `"cls"`**: BERT's pretraining head is called `cls`, the sequence-classification head `classifier`.
