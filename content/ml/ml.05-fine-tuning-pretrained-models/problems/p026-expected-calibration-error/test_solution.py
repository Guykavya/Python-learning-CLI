import numpy as np
import pytest

from solution import ece_table

CONF = [0.55, 0.58, 0.62, 0.65, 0.68, 0.75, 0.85, 0.95, 0.99, 1.0]
OK = [1, 0, 1, 1, 0, 1, 1, 1, 1, 1]


def test_hand_checked_case():
    rows, ece = ece_table(CONF, OK, bins=5)
    assert len(rows) == 5, f"{len(rows)} rows: every bin of 0.5-0.6, ..., 0.9-1.0 has examples here."
    want = [(0.5, 0.6, 2, 0.565, 0.5), (0.6, 0.7, 3, 0.65, 2 / 3), (0.7, 0.8, 1, 0.75, 1.0), (0.8, 0.9, 1, 0.85, 1.0),
            (0.9, 1.0, 3, 0.98, 1.0)]
    for got, w in zip(rows, want):
        assert got[2] == w[2], f"bin {w[0]}-{w[1]} should hold {w[2]} examples, got {got[2]} (1.0 belongs to the last bin)."
        assert np.allclose(got, w), f"row {got} should be {w} (lo, hi, n, mean confidence, accuracy)."
    assert abs(ece - 0.064) < 1e-9, f"ECE {ece:.6f}, expected 0.064: weight each bin's |gap| by its share of the examples."


def test_edge_rule():
    rows, _ = ece_table([0.5, 0.75, 1.0], [1, 1, 1], bins=2)
    assert [r[2] for r in rows] == [1, 2], "with edges 0.5, 0.75, 1.0: 0.5 -> first bin, 0.75 (an inner edge) -> the bin ABOVE, 1.0 -> last bin."
    rows, _ = ece_table([0.6249, 0.625], [1, 0], bins=4)
    assert [(r[0], r[2]) for r in rows] == [(0.5, 1), (0.625, 1)], "a confidence exactly on an edge starts the next bin: [lo, hi)."


def test_empty_bins_skipped_and_perfect_calibration():
    rows, ece = ece_table([0.95, 0.95, 0.95, 0.95], [1, 1, 1, 0], bins=5)
    assert len(rows) == 1 and rows[0][2] == 4, "only non-empty bins get a row."
    assert abs(ece - 0.2) < 1e-12, "confidence 0.95 with accuracy 0.75 gives ECE 0.2."
    _, ece = ece_table([0.75] * 4, [1, 1, 1, 0], bins=5)
    assert abs(ece) < 1e-12, "75% confident and 75% right is perfectly calibrated: ECE 0."


def test_types_and_errors():
    rows, ece = ece_table(CONF, OK)
    assert type(ece) is float and type(rows[0][2]) is int, "ece is a float and n an int."
    with pytest.raises(ValueError):
        ece_table([0.4, 0.9], [1, 1])
    with pytest.raises(ValueError):
        ece_table([0.9], [1, 0])
