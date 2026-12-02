# The base model is not a classifier yet

Chapter sections 1.1, 3.1 and 3.2. Loading a classifier from a pretrained checkpoint prints a warning like this:

```text
Some weights of BertForSequenceClassification were not initialized from the model checkpoint at
google/bert_uncased_L-4_H-256_A-4 and are newly initialized: ['classifier.bias', 'classifier.weight']
You should probably TRAIN this model on a down-stream task to be able to use it for predictions and inference.
```

The chapter then measured, on 1,066 validation reviews (balanced classes):

| model | validation accuracy |
|---|---|
| pretrained BERT-mini body + new head, untrained | 0.5047 |
| frozen BERT-mini, mean pooling + logistic regression (1,000 reviews) | 0.7017 |
| TF-IDF + logistic regression (1,000 reviews) | 0.6679 |

Answer in `answer.md`, in your own words:

1. What does the warning mean? Which part of the model is pretrained and which is not, and how big is the new part (BERT-mini:
   width 256, 2 labels)?
2. Why is the untrained classifier at 0.50, although its body "knows English"?
3. Why is a linear probe (frozen features + logistic regression) a useful first step before fine-tuning? What does its 0.70 tell you?

## Example

A good answer to part 1 might start: "The body was trained with masked-word prediction; the checkpoint has no weights for a sentiment
head, so ..."

## After you answer

Compare with the model answer and tick the checklist.
