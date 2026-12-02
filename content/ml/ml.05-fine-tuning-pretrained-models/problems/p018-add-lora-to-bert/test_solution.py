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

from solution import LoRALinear, add_lora


def test_query_and_value_are_wrapped_in_place():
    model = tiny_bert(0)
    out = add_lora(model, ("query", "value"), r=4, alpha=8)
    assert out is model, "add_lora must change the model in place and return it."
    for layer in model.bert.encoder.layer:
        att = layer.attention.self
        assert isinstance(att.query, LoRALinear) and isinstance(att.value, LoRALinear), "query and value must become LoRALinear."
        assert type(att.key) is nn.Linear, "key is not a target and must stay a plain nn.Linear."
    assert type(model.bert.pooler.dense) is nn.Linear, "only children whose NAME is in targets are wrapped."


def test_trainable_count_and_fraction():
    model = add_lora(tiny_bert(0), ("query", "value"), r=4, alpha=8)
    tr = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    assert tr == 2 * 2 * 4 * (32 + 32) + (32 * 2 + 2), f"{tr} trainable, expected 1090 = LoRA (1024) + classifier (66)."
    assert tr / total < 0.10, f"trainable share {tr / total:.1%} must be under 10%."
    names = [n for n, p in model.named_parameters() if p.requires_grad]
    assert all(n.endswith((".A", ".B")) or n.startswith("classifier") for n in names), f"unexpected trainable parameters: {names}"


def test_other_targets():
    model = add_lora(tiny_bert(0), ("query", "key", "value"), r=2, alpha=4)
    tr = sum(p.numel() for p in model.parameters() if p.requires_grad)
    assert tr == 3 * 2 * 2 * (32 + 32) + 66, f"{tr} trainable for query, key and value with r=2; expected 834."


def test_logits_unchanged_at_initialisation():
    model = tiny_bert(0).eval()
    x, m = pad(encode_texts(make_texts(6, seed=0)[0]))
    with torch.no_grad():
        before = model(input_ids=x, attention_mask=m).logits
        after = add_lora(model, ("query", "value"), r=4, alpha=8).eval()(input_ids=x, attention_mask=m).logits
    assert torch.allclose(before, after, atol=1e-6), "B = 0, so adding LoRA must not change the logits."


def test_training_changes_only_lora_and_head():
    texts, y = make_texts(32, seed=1)
    model = add_lora(tiny_bert(0), ("query", "value"), r=4, alpha=8)
    before = {n: p.detach().clone() for n, p in model.named_parameters()}
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-2)
    x, m = pad(encode_texts(texts))
    model.train()
    for _ in range(3):
        loss = F.cross_entropy(model(input_ids=x, attention_mask=m).logits, torch.tensor(y))
        opt.zero_grad()
        loss.backward()
        opt.step()
    for n, p in model.named_parameters():
        if n.endswith((".A", ".B")) or n.startswith("classifier"):
            continue
        assert torch.equal(before[n], p), f"{n} changed: the base model must stay frozen."
    q = model.bert.encoder.layer[0].attention.self.query
    assert q.B.abs().max() > 0, "B should have moved away from zero after training."
