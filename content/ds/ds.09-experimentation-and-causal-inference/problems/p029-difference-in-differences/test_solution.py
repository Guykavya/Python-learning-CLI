import numpy as np
import pandas as pd

from solution import did


def panel(seed=42, n_store=80, weeks=12):
    r = np.random.default_rng(seed)
    store = np.arange(n_store)
    treated = np.repeat([1, 0], n_store // 2)
    level = r.normal(100, 15, n_store) + 12 * treated                          # treated stores were already bigger
    parts = []
    for t in range(weeks):
        post = int(t >= 6)
        y = level + 1.5 * t + 6.0 * post * treated + r.normal(0, 4, n_store)    # common trend 1.5 a week, true effect +6
        parts.append(pd.DataFrame({"store": store, "week": t, "treated": treated, "post": post, "y": y}))
    return pd.concat(parts, ignore_index=True)


def test_exact_example():
    rows = [(0, 0, 100.0), (0, 1, 110.0), (1, 0, 112.0), (1, 1, 130.0)]
    r = did(pd.DataFrame(rows, columns=["treated", "post", "y"]))
    assert r["did"] == 8.0 and r["post_difference"] == 20.0 and r["before_after_treated"] == 18.0, "did = (130 - 112) - (110 - 100)."


def test_recovers_the_planted_effect_and_the_simple_comparisons_do_not():
    r = did(panel())
    assert abs(r["did"] - 6.0) < 1.2, f"the difference-in-differences estimate is {r['did']:.2f}; the true effect is 6."
    assert r["post_difference"] > 15 and r["before_after_treated"] > 12, "(the two simple comparisons mix the effect with the level gap and with the time trend)"
    for seed in (1, 2, 3):
        assert abs(did(panel(seed))["did"] - 6.0) < 1.5, f"the estimate must stay near 6 for every seed; failing seed {seed}: (treated after - treated before) - (control after - control before)."


def test_a_group_level_gap_and_a_common_trend_cancel():
    rows = []
    for g, level in [(0, 50.0), (1, 90.0)]:
        for post in (0, 1):
            for _ in range(3):
                rows.append((g, post, level + 7.0 * post))                      # same trend, no effect at all
    assert did(pd.DataFrame(rows, columns=["treated", "post", "y"]))["did"] == 0.0, "different levels and a shared trend give a difference-in-differences of 0."


def test_unbalanced_cells_use_cell_means():
    rows = [(0, 0, 10.0)] * 2 + [(0, 1, 20.0)] * 5 + [(1, 0, 30.0)] * 3 + [(1, 1, 50.0)]
    r = did(pd.DataFrame(rows, columns=["treated", "post", "y"]))
    assert r["did"] == 10.0, "work with the four cell MEANS, whatever the cell sizes."
