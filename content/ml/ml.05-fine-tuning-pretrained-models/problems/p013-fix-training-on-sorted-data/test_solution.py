import random

import numpy as np
import torch
from transformers import BertConfig, BertForSequenceClassification

from solution import fit_classifier

FILLER = ["the", "a", "movie", "film", "story", "plot", "was", "is", "really", "quite", "and", "this", "it", "acting"]
POS = ["good", "great", "fun", "lovely", "superb"]
NEG = ["bad", "awful", "dull", "boring", "poor"]
VOCAB = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"] + FILLER + POS + NEG
WORD_ID = {w: i for i, w in enumerate(VOCAB)}
PAD_ID = 0


def make_texts(n, seed):
    """n reviews: 3-6 filler words with exactly one positive or negative word inserted. Label 1 = positive."""
    rng = random.Random(seed)
    texts, labels = [], []
    for _ in range(n):
        label = rng.randrange(2)
        words = [rng.choice(FILLER) for _ in range(rng.randint(3, 6))]
        words.insert(rng.randint(0, len(words)), rng.choice(POS if label else NEG))
        texts.append(" ".join(words))
        labels.append(label)
    return texts, labels


def encode_texts(texts):
    """[CLS] word ids [SEP], no padding (a word-level stand-in for the tokeniser)."""
    return [[2] + [WORD_ID.get(w, 1) for w in t.split()] + [3] for t in texts]


def tiny_bert(seed=0, num_labels=2):
    torch.manual_seed(seed)
    cfg = BertConfig(vocab_size=len(VOCAB), hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
                     intermediate_size=64, max_position_embeddings=16, num_labels=num_labels)
    return BertForSequenceClassification(cfg)


def pad(ids):
    L = max(map(len, ids))
    x = torch.tensor([s + [PAD_ID] * (L - len(s)) for s in ids])
    m = torch.tensor([[1] * len(s) + [0] * (L - len(s)) for s in ids])
    return x, m


def accuracy(model, ids, y):
    model.eval()
    x, m = pad(ids)
    with torch.no_grad():
        pred = model(input_ids=x, attention_mask=m).logits.argmax(1)
    return (pred == torch.tensor(y)).sum().item() / len(y)


def sorted_set(n, seed):
    texts, y = make_texts(n, seed)
    pairs = sorted(zip(y, texts))                     # all label 0 first: the colleague's sorted file
    return [t for _, t in pairs], [l for l, _ in pairs]


def record_batches(model):
    batches = []

    def hook(module, args, kwargs):
        if module.training:
            x = kwargs.get("input_ids", args[0] if args else None)
            batches.append(x.clone())
    model.register_forward_pre_hook(hook, with_kwargs=True)
    return batches


def labels_of(batch, label_by_ids):
    return [label_by_ids[tuple(t for t in row.tolist() if t != PAD_ID)] for row in batch]


def test_batches_mix_both_classes():
    texts, y = sorted_set(200, seed=0)
    ids = encode_texts(texts)
    label_by_ids = {tuple(s): l for s, l in zip(ids, y)}
    model = tiny_bert(0)
    batches = record_batches(model)
    fit_classifier(model, ids, y, PAD_ID, epochs=2, lr=3e-3, seed=0)
    for k in range(3):
        labs = labels_of(batches[k], label_by_ids)
        assert len(set(labs)) == 2, (f"batch {k} holds only label {labs[0]}: the data are sorted by label, so walking through them "
                                     "in order gives one-class batches. Shuffle with rng.permutation every epoch.")
    assert len(batches) == 14, f"{len(batches)} training batches for 2 epochs of 200 examples in batches of 32 (expected 14)."
    assert not torch.equal(batches[0], batches[7]), "epoch 2 starts with the same batch as epoch 1: draw a NEW order each epoch."


def test_each_example_once_per_epoch():
    texts, y = sorted_set(100, seed=3)
    ids = encode_texts(texts)
    model = tiny_bert(0)
    batches = record_batches(model)
    fit_classifier(model, ids, y, PAD_ID, epochs=1, lr=3e-3, seed=0)
    seen = sorted(tuple(t for t in row.tolist() if t != PAD_ID) for b in batches for row in b)
    assert seen == sorted(tuple(s) for s in ids), "every example must appear exactly once per epoch (a permutation, not sampling)."


def test_held_out_accuracy():
    texts, y = sorted_set(200, seed=0)
    test_texts, test_y = make_texts(200, seed=100)
    model = tiny_bert(0)
    fit_classifier(model, encode_texts(texts), y, PAD_ID, epochs=22, lr=3e-3, seed=0)
    acc = accuracy(model, encode_texts(test_texts), test_y)
    assert acc >= 0.9, f"held-out accuracy {acc:.3f} after training on sorted data: the batches are still one class each."


def test_same_seed_same_model():
    texts, y = sorted_set(64, seed=1)
    models = []
    for _ in range(2):
        m = tiny_bert(0)
        fit_classifier(m, encode_texts(texts), y, PAD_ID, epochs=2, lr=3e-3, seed=7)
        models.append(m)
    for (n, a), (_, b) in zip(models[0].state_dict().items(), models[1].state_dict().items()):
        assert torch.equal(a, b), f"{n} differs between two runs with seed 7: use the seeded rng for the shuffle."
