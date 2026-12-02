import math

import pytest
import torch
import torch.nn.functional as F

import solution as charlm

TEXT = ("the quick brown fox jumps over the lazy dog. " * 40) + "pack my box with five dozen liquor jugs. " * 20
SHORT = "the quick brown fox jumps over the lazy dog. pack my box with fi"          # 64 characters


@pytest.fixture(scope="module")
def setup():
    vocab = charlm.CharVocab.fit(TEXT)
    ids = torch.tensor(vocab.encode(TEXT))
    cfg = charlm.Config(block_size=32, n_layers=2, n_heads=2, width=32, steps=60, batch_size=8, seed=1)
    return vocab, ids, cfg


def make(setup):
    vocab, ids, cfg = setup
    charlm.seed_everything(cfg.seed)
    return charlm.GPT(len(vocab), cfg)


def test_vocab_roundtrip_and_strictness(setup):
    vocab = setup[0]
    assert vocab.itos == sorted(set(TEXT)), "CharVocab.fit must keep the sorted distinct characters of the text, nothing else."
    assert vocab.decode(vocab.encode("the dog")) == "the dog", "decode(encode(s)) must give s back."
    with pytest.raises(ValueError, match="not in the vocabulary"):
        vocab.encode("the dög")


def test_output_shape_and_initial_loss(setup):
    vocab, ids, cfg = setup
    m = make(setup)
    x, y = charlm.get_batch(ids, 4, 16, torch.Generator().manual_seed(0))
    assert torch.equal(x[:, 1:], y[:, :-1]), "get_batch: y must be x shifted by one position."
    logits = m(x)
    assert logits.shape == (4, 16, len(vocab)), "logits must be (B, T, V): one score per vocabulary entry at every position."
    loss = F.cross_entropy(logits.reshape(-1, len(vocab)), y.reshape(-1)).item()
    assert abs(loss - math.log(len(vocab))) < 0.15, f"initial loss {loss:.3f} should be about ln V = {math.log(len(vocab)):.3f}: check initialisation and the loss."
    assert m.head.weight is m.tok.weight, "tie the output layer to the token embedding (self.head.weight = self.tok.weight)."


def test_causality_no_leak_from_future(setup):
    vocab, ids, cfg = setup
    m = make(setup).eval()
    x = ids[:20][None].clone()
    with torch.no_grad():
        base = m(x)
        x2 = x.clone(); x2[0, 12:] = (x2[0, 12:] + 1) % len(vocab)
        changed = m(x2)
    assert torch.allclose(base[0, :12], changed[0, :12], atol=1e-6), "outputs before position 12 changed: the model reads the future (check the causal mask)."
    assert not torch.allclose(base[0, 12:], changed[0, 12:]), "outputs after the change should differ."


def test_overfits_a_64_character_text(setup):
    vocab = charlm.CharVocab.fit(SHORT)
    ids = torch.tensor(vocab.encode(SHORT))
    cfg = charlm.Config(block_size=16, n_layers=2, n_heads=2, width=32, steps=300, batch_size=16, seed=0)
    charlm.seed_everything(cfg.seed)
    m = charlm.GPT(len(vocab), cfg)
    hist = charlm.train(m, ids, ids, cfg)
    assert len(hist) == 300, "train must return the list of the training losses, one per step."
    final = sum(hist[-20:]) / 20
    assert final < 0.3, (f"after 300 steps the loss on a 64-character text is {final:.3f}; a correct model memorises it (measured about 0.08). "
                         "Check the target shift, zero_grad, the mask, and the warm-up/cosine schedule.")


def test_training_is_deterministic(setup):
    vocab, ids, cfg = setup
    a, b = make(setup), make(setup)
    charlm.train(a, ids, ids, cfg)
    charlm.train(b, ids, ids, cfg)
    for (n, pa), (_, pb) in zip(a.state_dict().items(), b.state_dict().items()):
        assert torch.equal(pa, pb), f"{n} differs between two identical runs: seed every source of randomness"


def test_weight_decay_only_on_matrices(setup):
    m = make(setup)
    opt = charlm.make_optimizer(m, setup[2])
    for group in opt.param_groups:
        dims = {p.dim() for p in group["params"]}
        if group["weight_decay"] > 0:
            assert min(dims) >= 2, "weight decay must apply only to matrices and embeddings (dim >= 2)."
        else:
            assert max(dims) < 2, "biases and layer-norm parameters (dim < 2) get no weight decay."


def test_kv_cache_matches_full_forward(setup):
    vocab, ids, cfg = setup
    m = make(setup).eval()
    x = ids[:24][None]
    with torch.no_grad():
        full = m(x)
        caches = m.new_caches()
        parts = [m(x[:, :8], caches)] + [m(x[:, t:t + 1], caches) for t in range(8, 24)]
    assert torch.allclose(full, torch.cat(parts, 1), atol=1e-5), "cached logits differ from full recomputation: position offsets or mask in the cache path are wrong"


def test_generation_rules(setup):
    vocab, ids, cfg = setup
    m = make(setup)
    p = vocab.encode("the ")
    assert charlm.generate(m, p, 10, seed=5) == charlm.generate(m, p, 10, seed=5), "same seed must give the same text"
    assert charlm.generate(m, p, 10, seed=5) == charlm.generate(m, p, 10, seed=5, use_cache=False), "cached and uncached generation must agree"
    assert charlm.generate(m, p, 10, top_k=1, seed=1) == charlm.generate(m, p, 10, greedy=True), "top_k=1 is greedy decoding"
    out = charlm.generate(m, p, 10)
    assert len(out) == len(p) + 10 and all(0 <= i < len(vocab) for i in out), "generate returns prompt + n_new valid ids."
    assert len(charlm.generate(m, p, 60, use_cache=False)) == len(p) + 60, "without the cache the window slides past block_size."
    with pytest.raises(ValueError):
        charlm.generate(m, p, 100)                                          # longer than block_size with the cache
    with pytest.raises(ValueError):
        charlm.generate(m, p, 5, temperature=0.0)
    with pytest.raises(ValueError):
        charlm.generate(m, [], 5)


def test_top_p_keeps_the_nucleus():
    probs = charlm.next_token_probs(torch.tensor([[3.0, 2.0, 1.0, 0.0]]), top_p=0.5)[0]
    assert probs[0] == 1.0 and probs[1:].sum() == 0, "a very small p must keep only the most likely token (the first token is always kept)"


def test_artifact_roundtrip(setup, tmp_path):
    vocab, ids, cfg = setup
    m = make(setup)
    charlm.save_artifact(tmp_path / "w.pt", m, vocab, cfg)
    w = charlm.Writer(tmp_path / "w.pt")
    x = torch.tensor([vocab.encode("the quick")])
    with torch.no_grad():
        assert torch.allclose(m.eval()(x), w.model(x), atol=1e-6), "loaded model must give the same logits as the saved one"
    assert w.write("the ", 8, seed=2) == vocab.decode(charlm.generate(m, vocab.encode("the "), 8, seed=2)), "Writer.write must reproduce the in-memory model."
    with pytest.raises(ValueError):
        w.write("café", 5)
