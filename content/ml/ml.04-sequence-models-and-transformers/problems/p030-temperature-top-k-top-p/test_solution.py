import math

import pytest
import torch
import torch.nn.functional as F

from solution import next_token_probs

TOY = torch.tensor([[4.0, 3.0, 2.0, 1.0, 0.0, -1.0]], dtype=torch.float64)


def test_plain_softmax_and_rows_sum_to_one():
    g = torch.Generator().manual_seed(0)
    logits = torch.randn(5, 30, generator=g, dtype=torch.float64)
    for kw in ({}, {"temperature": 0.7}, {"top_k": 4}, {"top_p": 0.5}, {"temperature": 1.5, "top_k": 10, "top_p": 0.8}):
        p = next_token_probs(logits, **kw)
        assert tuple(p.shape) == (5, 30), "the result has the shape of the logits, (B, V)."
        torch.testing.assert_close(p.sum(-1), torch.ones(5, dtype=torch.float64), msg=f"{kw}: every row must sum to 1.")
    torch.testing.assert_close(next_token_probs(logits), F.softmax(logits, -1), msg="with no filter the result is the softmax.")


def test_temperature():
    sharp = next_token_probs(TOY, temperature=0.5)[0]
    assert abs(sharp[0].item() - 0.8650) < 1e-3, "temperature 0.5 divides the logits by 0.5 before the softmax: p[0] is about 0.865."
    flat = next_token_probs(TOY, temperature=2.0)[0]
    assert abs(flat[0].item() - 0.4136) < 1e-3, "temperature 2 flattens: p[0] is about 0.414."
    cold = next_token_probs(TOY, temperature=1e-3)[0]
    assert cold[0].item() > 0.999, "as the temperature goes to 0 the distribution approaches the argmax."
    with pytest.raises(ValueError):
        next_token_probs(TOY, temperature=0.0)


def test_top_k_keeps_k_tokens():
    p = next_token_probs(TOY, top_k=2)[0]
    assert (p[2:] == 0).all() and abs(p[0].item() - 0.7311) < 1e-3, "top_k=2 keeps the two largest logits and renormalises them."
    assert int((next_token_probs(TOY, top_k=1)[0] > 0).sum()) == 1, "top_k=1 leaves a single token (greedy)."
    assert int((next_token_probs(TOY, top_k=100)[0] > 0).sum()) == 6, "top_k larger than V keeps everything: use min(top_k, V)."


def test_top_p_keeps_the_smallest_nucleus():
    probs = torch.tensor([[0.5, 0.2, 0.15, 0.1, 0.05]], dtype=torch.float64)
    p = next_token_probs(probs.log(), top_p=0.8)[0]
    torch.testing.assert_close(p, torch.tensor([0.5, 0.2, 0.15, 0, 0], dtype=torch.float64) / 0.85, msg=(
        "top_p=0.8: the mass before tokens 0, 1, 2 is 0, 0.5, 0.7 (kept); before token 3 it is 0.85 > 0.8 (dropped)."))
    one = next_token_probs(probs.log(), top_p=0.01)[0]
    assert one[0].item() == 1.0, "a tiny top_p keeps exactly the most likely token, never nothing (no nan)."
    shuffled = torch.tensor([[0.1, 0.5, 0.05, 0.15, 0.2]], dtype=torch.float64).log()
    q = next_token_probs(shuffled, top_p=0.8)[0]
    assert (q > 0).tolist() == [False, True, False, True, True], "the nucleus must be put back at the ORIGINAL token positions (scatter)."


def test_temperature_is_applied_before_top_p():
    logits = torch.tensor([[0.5, 0.3, 0.2]], dtype=torch.float64).log()
    p = next_token_probs(logits, temperature=0.5, top_p=0.6)[0]
    assert p.tolist() == [1.0, 0.0, 0.0], (
        f"got {p.tolist()}: at temperature 0.5 the top token has probability 0.66 > 0.6, so the nucleus is that token alone. "
        "Divide by the temperature first.")
