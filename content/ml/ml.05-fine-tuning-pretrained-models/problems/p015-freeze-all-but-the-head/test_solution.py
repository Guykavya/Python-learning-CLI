import random

import torch
import torch.nn.functional as F
from transformers import BertConfig, BertForSequenceClassification

from solution import _is_head, freeze_body, make_optimizer, n_trainable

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


def test_is_head():
    assert _is_head("classifier.weight") and _is_head("bert.pooler.dense.bias"), "classifier and pooler parameters are the head."
    assert not _is_head("bert.embeddings.word_embeddings.weight"), "embeddings are body."
    assert not _is_head("bert.encoder.layer.0.attention.self.query.weight"), "encoder layers are body."


def test_trainable_count_is_the_head():
    model = freeze_body(tiny_bert(0))
    assert model is not None, "freeze_body must return the model."
    want = (32 * 32 + 32) + (32 * 2 + 2)
    assert n_trainable(model) == want, f"{n_trainable(model)} trainable, expected {want} = pooler (1056) + classifier (66)."
    total = sum(p.numel() for p in model.parameters())
    assert total > 10 * want, "n_trainable must count only parameters with requires_grad=True."


def test_optimizer_holds_only_trainable_parameters():
    model = freeze_body(tiny_bert(0))
    opt = make_optimizer(model, 1e-2)
    params = [p for g in opt.param_groups for p in g["params"]]
    assert all(p.requires_grad for p in params), "the optimiser received frozen parameters: pass only those with requires_grad."
    assert sum(p.numel() for p in params) == n_trainable(model), "the optimiser must hold every trainable parameter."
    decays = {g["weight_decay"] for g in opt.param_groups if any(p.ndim < 2 for p in g["params"])}
    assert decays == {0.0}, "biases (ndim < 2) must have weight_decay 0."


def test_training_moves_only_the_head():
    texts, y = make_texts(32, seed=0)
    model = freeze_body(tiny_bert(0))
    before = {n: p.detach().clone() for n, p in model.named_parameters()}
    opt = make_optimizer(model, 1e-2)
    x, m = pad(encode_texts(texts))
    model.train()
    for _ in range(3):
        loss = F.cross_entropy(model(input_ids=x, attention_mask=m).logits, torch.tensor(y))
        opt.zero_grad()
        loss.backward()
        opt.step()
    for n, p in model.named_parameters():
        if _is_head(n):
            continue
        assert torch.equal(before[n], p), f"{n} changed although the body is frozen."
    assert not torch.equal(before["classifier.weight"], model.classifier.weight), "the classifier must have been trained."
