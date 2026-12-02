## Walk-through

A strong answer builds one idea: batch norm's output for one example **depends on the other examples in the batch** during training,
and on **stored averages** during evaluation. Each symptom follows from it:

- (a) wrong mode: in training mode a batch of one normalises the example by itself, so the output carries no information;
- (b) tiny batches: the batch statistics are noisy, so training is noisy and the running averages are poor;
- (c) layer norm removes the dependence on the batch by normalising each example over its own features;
- shift: stored averages describe the training data, not necessarily the data seen later.

The chapter's evidence: section 11.2 checks that evaluation with running statistics matches PyTorch, section 11.4 lists the
pitfalls and shows that `layer_norm` gives the same answer for an example alone or inside a batch.
