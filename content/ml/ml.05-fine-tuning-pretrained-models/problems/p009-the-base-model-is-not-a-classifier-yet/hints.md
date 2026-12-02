## Hint 1

What task was BERT-mini pretrained on? Does that task need a layer with 2 outputs for "negative / positive"?

## Hint 2

A linear layer from 256 features to 2 classes has `256 · 2` weights plus 2 biases. What do those weights do before training?

## Hint 3

Structure: (1) checkpoint has body only, head is new and random (514 parameters); (2) random head = random decision = 0.5 on balanced
data; (3) probe = frozen features + logistic regression: cheap, tests the pipeline, measures what the features contain, sets the bar.
