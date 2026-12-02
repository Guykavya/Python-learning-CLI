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


def test_returns_one_loss_per_epoch_and_loss_falls():
    texts, y = make_texts(16, seed=5)
    model = tiny_bert(0)
    hist = fit_classifier(model, encode_texts(texts), y, PAD_ID, epochs=40, lr=3e-3, seed=0)
    assert isinstance(hist, list) and len(hist) == 40, "return a list with the mean training loss of every epoch."
    assert abs(hist[0] - 0.693) < 0.15, f"first epoch loss {hist[0]:.3f}: an untrained 2-class head should start near ln 2 = 0.693."
    assert hist[-1] < 0.2 * hist[0], f"loss {hist[0]:.3f} -> {hist[-1]:.3f} on 16 examples: did sched.step() and opt.step() run?"
    assert accuracy(model, encode_texts(texts), y) == 1.0, "the model must fit its 16 training examples exactly."


def test_generalises_to_held_out_reviews():
    texts, y = make_texts(200, seed=0)
    test_texts, test_y = make_texts(200, seed=100)
    model = tiny_bert(0)
    fit_classifier(model, encode_texts(texts), y, PAD_ID, epochs=22, lr=3e-3, seed=0)
    acc = accuracy(model, encode_texts(test_texts), test_y)
    assert acc >= 0.9, (f"held-out accuracy {acc:.3f} (the reference reaches 1.0): check the attention mask, the shuffle, "
                        "the schedule (warm-up then decay) and that labels follow the batch order.")


def test_same_seed_same_model():
    texts, y = make_texts(48, seed=1)
    models = []
    for _ in range(2):
        m = tiny_bert(0)
        fit_classifier(m, encode_texts(texts), y, PAD_ID, epochs=2, lr=3e-3, seed=4)
        models.append(m)
    for (n, a), (_, b) in zip(models[0].state_dict().items(), models[1].state_dict().items()):
        assert torch.equal(a, b), f"{n} differs between two runs with seed 4: seed the data order AND torch (dropout)."


def test_model_left_in_eval_mode():
    texts, y = make_texts(8, seed=2)
    m = tiny_bert(0)
    fit_classifier(m, encode_texts(texts), y, PAD_ID, epochs=1, lr=1e-3, seed=0)
    assert not m.training, "leave the model in eval() mode after training, ready for predictions."
