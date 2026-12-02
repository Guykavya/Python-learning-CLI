## Walk-through

LoRA rests on one hypothesis (the task-specific update has low rank) and three design choices that follow from it: freeze the base
(memory, storage, no forgetting), start the update at exactly zero (keep the pretrained behaviour at step 0), and let `r` and the
targets trade capacity for cost. The measurements show the hypothesis holds well enough for sentiment classification: 1% of the
parameters reach full fine-tuning accuracy.
