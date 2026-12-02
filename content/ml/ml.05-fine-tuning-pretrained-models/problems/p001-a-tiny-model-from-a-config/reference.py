import torch
from transformers import BertConfig, BertForSequenceClassification


def tiny_classifier(vocab_size, num_labels, seed):
    """A tiny BertForSequenceClassification built from a BertConfig (no download), seeded, in eval mode."""
    torch.manual_seed(seed)
    cfg = BertConfig(vocab_size=vocab_size, hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
                     intermediate_size=64, max_position_embeddings=16, num_labels=num_labels)
    return BertForSequenceClassification(cfg).eval()
