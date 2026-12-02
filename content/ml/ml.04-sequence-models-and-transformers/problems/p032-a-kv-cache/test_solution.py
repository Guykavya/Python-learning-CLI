import pytest
import torch

from solution import GPT, sample, sample_cached


def model(seed=0, block=32):
    torch.manual_seed(seed)
    return GPT(20, block_size=block, C=32, n_heads=4, n_layers=2).eval()


def test_cache_grows_by_one_position_per_token():
    m = model()
    caches = m.new_caches()
    with torch.no_grad():
        m(torch.tensor([[1, 2, 3, 4, 5]]), caches)
        assert caches[0]["k"] is not None and tuple(caches[0]["k"].shape) == (1, 4, 5, 8), (
            "after a 5-token prompt every layer's cache must hold keys of shape (B, heads, 5, d) = (1, 4, 5, 8).")
        for n in range(6, 9):
            m(torch.tensor([[n]]), caches)
            for layer, c in enumerate(caches):
                assert c["k"].shape[2] == n and c["v"].shape[2] == n, f"layer {layer}: after {n} tokens the cache must hold {n} positions."


def test_incremental_logits_equal_the_full_forward():
    m = model(1).double()
    ids = torch.randint(0, 20, (2, 24), generator=torch.Generator().manual_seed(0))
    with torch.no_grad():
        full = m(ids)
        caches = m.new_caches()
        parts = [m(ids[:, :10], caches)] + [m(ids[:, t:t + 1], caches) for t in range(10, 24)]
    torch.testing.assert_close(torch.cat(parts, dim=1), full, atol=1e-10, rtol=0, msg=(
        "cached logits differ from the full forward: the new tokens need positions start..start+T-1 and must attend to ALL cached keys."))


def test_greedy_cached_equals_uncached():
    for seed in range(3):
        m = model(seed)
        a = sample(m, [3, 1, 4], 20, temperature=0)
        b = sample_cached(m, [3, 1, 4], 20, temperature=0)
        assert isinstance(b, list) and len(b) == 23 and all(isinstance(i, int) for i in b), "return prompt + n_new ids as a list of ints."
        assert a == b, f"seed {seed}: greedy decoding with the cache must give exactly the same tokens as without it."


def test_seeded_sampling_matches():
    m = model(2)
    for kw in ({"temperature": 0.8}, {"temperature": 1.0, "top_k": 5}, {"temperature": 1.0, "top_p": 0.9}):
        assert sample(m, [7], 25, seed=3, **kw) == sample_cached(m, [7], 25, seed=3, **kw), (
            f"{kw}: with the same seed the cached sampler must draw the same tokens (same generator, same order).")


def test_too_long_for_the_cache_raises():
    m = model(block=8)
    with pytest.raises(ValueError):
        sample_cached(m, [1, 2, 3], 6)
    assert len(sample_cached(m, [1, 2, 3], 5, temperature=0)) == 8, "prompt + new tokens equal to block_size must still work."
