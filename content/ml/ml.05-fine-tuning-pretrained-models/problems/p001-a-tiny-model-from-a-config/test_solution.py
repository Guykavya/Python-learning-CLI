import torch
from transformers import BertForSequenceClassification

from solution import tiny_classifier


def n_params(m):
    return sum(p.numel() for p in m.parameters())


def test_type_and_size():
    m = tiny_classifier(30, 2, seed=0)
    assert isinstance(m, BertForSequenceClassification), "return a BertForSequenceClassification built from a BertConfig."
    assert n_params(m) < 100_000, f"{n_params(m):,} parameters: use hidden_size=32, 2 layers, 2 heads, intermediate_size=64."
    assert m.config.hidden_size == 32 and m.config.num_hidden_layers == 2, "use the configuration given in problem.md."


def test_logits_shape_for_each_num_labels():
    x = torch.tensor([[2, 7, 9, 3, 0], [2, 5, 5, 6, 3]])
    for k in (2, 3, 5):
        m = tiny_classifier(30, k, seed=0)
        out = m(input_ids=x).logits
        assert tuple(out.shape) == (2, k), f"logits should be (N, num_labels) = (2, {k}), got {tuple(out.shape)}: pass num_labels to BertConfig."


def test_same_seed_same_weights_whatever_the_global_state():
    torch.manual_seed(123)
    a = tiny_classifier(30, 2, seed=7)
    torch.randn(1000)
    b = tiny_classifier(30, 2, seed=7)
    for (n, p), (_, q) in zip(a.state_dict().items(), b.state_dict().items()):
        assert torch.equal(p, q), f"{n} differs between two calls with seed 7: call torch.manual_seed(seed) right before building the model."


def test_different_seed_different_head():
    a, b = tiny_classifier(30, 2, seed=0), tiny_classifier(30, 2, seed=1)
    assert not torch.equal(a.classifier.weight, b.classifier.weight), "seeds 0 and 1 gave the same head: is the seed used at all?"


def test_eval_mode_is_repeatable():
    m = tiny_classifier(30, 2, seed=0)
    assert not m.training, "return the model in eval mode (model.eval()) so dropout is off."
    x = torch.tensor([[2, 7, 9, 3]])
    with torch.no_grad():
        assert torch.equal(m(input_ids=x).logits, m(input_ids=x).logits), "two calls on the same input differ: dropout is still on."
