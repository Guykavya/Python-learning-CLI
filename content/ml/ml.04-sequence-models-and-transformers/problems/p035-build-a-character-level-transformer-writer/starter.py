"""charlm: a small character-level GPT (PyTorch). Build every piece; the tests describe what each must do."""
import dataclasses, math, random
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclasses.dataclass
class Config:
    block_size: int = 64
    n_layers: int = 3
    n_heads: int = 4
    width: int = 80
    steps: int = 2000
    batch_size: int = 32
    lr: float = 3e-3
    weight_decay: float = 0.01
    warmup: int = 50
    clip: float = 1.0
    seed: int = 0


class CharVocab:
    """Characters seen in the training text. Encoding is STRICT: an unknown character raises ValueError."""
    def __init__(self, chars):
        self.itos = list(chars)

    @classmethod
    def fit(cls, text):
        raise NotImplementedError("CharVocab.fit: build the sorted vocabulary of the text")

    def __len__(self):
        return len(self.itos)

    def encode(self, s):
        raise NotImplementedError("CharVocab.encode")

    def decode(self, ids):
        raise NotImplementedError("CharVocab.decode")


class GPT(nn.Module):
    """Token + position embeddings, n_layers pre-norm blocks with causal multi-head attention and a KV cache, final LayerNorm,
    output layer tied to the token embedding."""
    def __init__(self, vocab_size, cfg):
        super().__init__()
        raise NotImplementedError("GPT: write CausalSelfAttention, Block and GPT")

    def new_caches(self):
        raise NotImplementedError("GPT.new_caches")

    def forward(self, idx, caches=None):
        raise NotImplementedError("GPT.forward")


def seed_everything(seed):
    raise NotImplementedError("seed_everything")


def get_batch(data, B, T, gen):
    raise NotImplementedError("get_batch")


def eval_loss(model, data, T, B=64, n_batches=40, seed=123):
    raise NotImplementedError("eval_loss")


def make_optimizer(model, cfg):
    raise NotImplementedError("make_optimizer")


def train(model, train_data, val_data, cfg, log_every=0):
    raise NotImplementedError("train")


def next_token_probs(logits, temperature=1.0, top_k=None, top_p=None):
    raise NotImplementedError("next_token_probs")


def generate(model, prompt_ids, n_new, greedy=False, temperature=1.0, top_k=None, top_p=None, seed=0, use_cache=True):
    raise NotImplementedError("generate")


def save_artifact(path, model, vocab, cfg):
    raise NotImplementedError("save_artifact")


class Writer:
    """Loads an artefact and writes text. Validates the prompt."""
    def __init__(self, path):
        raise NotImplementedError("Writer")

    def write(self, prompt, n_chars=100, **kw):
        raise NotImplementedError("Writer.write")
