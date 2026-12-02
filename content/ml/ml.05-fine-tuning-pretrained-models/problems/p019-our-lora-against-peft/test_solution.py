import copy
import random

import torch
import torch.nn.functional as F
from torch import nn
from transformers import BertConfig, BertForSequenceClassification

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

from solution import LoRALinear, add_lora, copy_into_peft, peft_lora


def n_trainable(m):
    return sum(p.numel() for p in m.parameters() if p.requires_grad)


def pair(r=4, alpha=8):
    base = tiny_bert(0)
    return add_lora(copy.deepcopy(base), ("query", "value"), r=r, alpha=alpha), peft_lora(copy.deepcopy(base), r, alpha)


def logits(m, x, mask):
    m.eval()
    with torch.no_grad():
        return m(input_ids=x, attention_mask=mask).logits


def test_same_trainable_count():
    for r in (2, 4):
        ours, pm = pair(r=r, alpha=2 * r)
        want = 2 * 2 * r * (32 + 32) + 66
        assert n_trainable(pm) == want, (f"peft model has {n_trainable(pm)} trainable, expected {want}: use target_modules "
                                         "['query', 'value'] and task_type='SEQ_CLS' (which also trains the classifier).")
        assert n_trainable(ours) == n_trainable(pm), "our LoRA and peft must train the same number of parameters."


def test_same_scale():
    ours, pm = pair(r=4, alpha=8)
    layer = pm.base_model.model.bert.encoder.layer[0].attention.self.query
    assert layer.scaling["default"] == ours.bert.encoder.layer[0].attention.self.query.scale == 2.0, "both must scale by alpha / r = 2."


def test_same_logits_after_copying_a_and_b():
    ours, pm = pair(r=4, alpha=8)
    g = torch.Generator().manual_seed(3)
    with torch.no_grad():
        for mod in ours.modules():
            if isinstance(mod, LoRALinear):
                mod.B.copy_(torch.randn(mod.B.shape, generator=g) * 0.5)     # pretend training happened
    x, m = pad(encode_texts(make_texts(8, seed=2)[0]))
    assert not torch.allclose(logits(ours, x, m), logits(pm, x, m), atol=1e-5), "before copying, the models should differ."
    n = copy_into_peft(ours, pm)
    assert n == 4, f"copied {n} layers; there are 4 (query and value in 2 layers)."
    assert torch.allclose(logits(ours, x, m), logits(pm, x, m), atol=1e-5), (
        "after copying A and B the logits must agree: A -> lora_A['default'].weight, B -> lora_B['default'].weight.")
