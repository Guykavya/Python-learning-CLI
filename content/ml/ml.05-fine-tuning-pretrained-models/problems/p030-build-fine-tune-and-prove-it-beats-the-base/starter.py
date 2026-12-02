"""Fine-tune a tiny BERT and prove it beats the base model: majority, base, probe, fine-tuned, paired intervals."""
import math

import numpy as np
import torch
import torch.nn.functional as F
from transformers import BertConfig, BertForSequenceClassification, get_linear_schedule_with_warmup


def run_experiment(train_ids, train_y, test_ids, test_y, vocab_size, pad_id, seed=0, epochs=22, lr=3e-3):
    """Return the report dict described in problem.md. Write helpers (build_model, make_batch, fit_classifier, features,
    linear_probe, paired) above this function."""
    raise NotImplementedError("run_experiment")
