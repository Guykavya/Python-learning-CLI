import pytest
import torch
from transformers import BertConfig, BertForSequenceClassification

from solution import add_lora, load_adapter, save_adapter


def base_model(head_seed=None):
    torch.manual_seed(0)                       # the same "pretrained" body every time
    m = BertForSequenceClassification(BertConfig(vocab_size=1000, hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
                                                 intermediate_size=64, max_position_embeddings=16, num_labels=2))
    if head_seed is not None:                  # a different random head, as after a new from_pretrained
        torch.manual_seed(head_seed)
        m.classifier.reset_parameters()
    return m


def trained(seed=1):
    m = add_lora(base_model(), ("query", "value"), r=4, alpha=8)
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():                      # pretend training happened: change every trainable tensor
        for p in m.parameters():
            if p.requires_grad:
                p.add_(torch.randn(p.shape, generator=g) * 0.3)
    return m.eval()


X = torch.tensor([[2, 10, 20, 30, 3, 0], [2, 40, 50, 60, 70, 3]])
M = (X != 0).long()


def test_only_lora_and_head_are_saved(tmp_path):
    save_adapter(trained(), tmp_path / "a.pt")
    state = torch.load(tmp_path / "a.pt", weights_only=True)
    assert isinstance(state, dict) and state, "save a non-empty {name: tensor} dict."
    for n in state:
        assert n.endswith((".A", ".B")) or n.startswith("classifier"), f"{n} is not a LoRA or head tensor: save trainable ones only."
    assert any(n.startswith("classifier") for n in state), "the classifier is new and trained: it belongs in the adapter."
    assert sum(t.numel() for t in state.values()) == 1024 + 66, "the adapter holds the 1024 LoRA numbers and the 66 head numbers."


def test_file_is_small(tmp_path):
    m = trained()
    save_adapter(m, tmp_path / "a.pt")
    torch.save(m.state_dict(), tmp_path / "full.pt")
    small, full = (tmp_path / "a.pt").stat().st_size, (tmp_path / "full.pt").stat().st_size
    assert small < 0.10 * full, f"adapter {small} bytes vs full model {full} bytes: must be under 10%."


def test_fresh_base_plus_adapter_reproduces_logits(tmp_path):
    m = trained()
    save_adapter(m, tmp_path / "a.pt")
    fresh = add_lora(base_model(head_seed=123), ("query", "value"), r=4, alpha=8).eval()
    with torch.no_grad():
        want = m(input_ids=X, attention_mask=M).logits
        assert not torch.allclose(fresh(input_ids=X, attention_mask=M).logits, want), "the fresh model should differ before loading."
        out = load_adapter(fresh, tmp_path / "a.pt")
        assert out is fresh, "load_adapter must return the model."
        got = fresh(input_ids=X, attention_mask=M).logits
    assert torch.allclose(got, want, atol=1e-6), "base + adapter must reproduce the trained logits (A, B AND the head)."


def test_adapter_for_another_structure_is_rejected(tmp_path):
    save_adapter(trained(), tmp_path / "a.pt")
    other = add_lora(base_model(), ("query",), r=4, alpha=8)        # value is not wrapped in this model
    with pytest.raises(ValueError):
        load_adapter(other, tmp_path / "a.pt")
