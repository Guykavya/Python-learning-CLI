import torch
from transformers import BertConfig, BertForSequenceClassification


def tiny_classifier(vocab_size, num_labels, seed):
    """A tiny BertForSequenceClassification built from a BertConfig (no download), seeded, in eval mode."""
    raise NotImplementedError("build BertConfig(...) and BertForSequenceClassification(cfg) after torch.manual_seed(seed)")
