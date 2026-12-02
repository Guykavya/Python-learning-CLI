import math

import numpy as np

from conftest import decile_edges, make_customers
from solution import psi_numeric

INF = np.inf
REF = [1, 2, 3, 4, 5, 6, 7, 8]
EDGES = [-INF, 3.5, 6.5, INF]


def test_identical_samples_give_zero():
    assert psi_numeric(REF, REF, EDGES) == 0.0, "The same sample against itself has equal shares in every bin: every term is 0."


def test_a_hand_checked_three_bin_case():
    got = psi_numeric(REF, [1, 2, 3, 4, 5, 7, 8, 9], EDGES)
    assert abs(got - 0.25 * math.log(1.5)) < 1e-9, f"Shares 3/8, 2/8, 3/8 against 3/8, 3/8, 2/8 give 0 + (-1/8)ln(2/3) + (1/8)ln(3/2) = 0.25 ln 1.5 = 0.101366; got {got}."


def test_an_empty_bin_uses_eps_instead_of_log_zero():
    cur = [1, 2, 7, 8, 9, 10, 11, 12]                    # shares 2/8, 0, 6/8
    p, q = [3 / 8, 3 / 8, 2 / 8], [2 / 8, 1e-4, 6 / 8]
    expected = sum((b - a) * math.log(b / a) for a, b in zip(p, q))
    got = psi_numeric(REF, cur, EDGES)
    assert np.isfinite(got), "An empty bin must not give inf or nan: clip the shares from below at eps."
    assert abs(got - expected) < 1e-9, f"Expected {expected:.6f} (the empty bin counts as eps = 1e-4); got {got:.6f}."


def test_eps_is_a_parameter():
    cur = [1, 2, 7, 8, 9, 10, 11, 12]
    assert psi_numeric(REF, cur, EDGES, eps=1e-2) != psi_numeric(REF, cur, EDGES, eps=1e-4), "Use the eps argument for the clipping."
    p, q = [3 / 8, 3 / 8, 2 / 8], [2 / 8, 1e-2, 6 / 8]
    assert abs(psi_numeric(REF, cur, EDGES, eps=1e-2) - sum((b - a) * math.log(b / a) for a, b in zip(p, q))) < 1e-9, "PSI is sum((q - p) * log(q / p)) over the bins with the clipped proportions: check eps is used for clipping."


def test_outer_infinite_edges_catch_values_outside_the_reference_range():
    cur = [-100, -50, 0, 100, 200, 300, 400, 500]       # 3 below the range, 5 above: bins 1 and 3 hold everything, bin 2 is empty
    got = psi_numeric(REF, cur, EDGES)
    assert np.isfinite(got) and got > 0.5, f"Values below the first or above the last finite edge belong to the outer bins (edges -inf and +inf); got {got}."


def test_it_is_symmetric_and_never_negative():
    a = np.array([1, 2, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10])
    b = np.array([2, 3, 3, 4, 4, 5, 8, 9, 9, 10, 11, 12])
    edges = decile_edges(a, bins=4)
    assert abs(psi_numeric(a, b, edges) - psi_numeric(b, a, edges)) < 1e-12, "PSI swaps cur and ref without changing: (q-p)*ln(q/p) is symmetric."
    assert psi_numeric(a, b, edges) >= 0, "Each term (q-p)*ln(q/p) is >= 0, so PSI is never negative."


def test_the_chapter_scale_on_customer_spend(ref_spend):
    edges = decile_edges(ref_spend)
    same = [psi_numeric(ref_spend, make_customers(1000, seed=s).monthly_spend.to_numpy(), edges) for s in (11, 12, 13)]
    assert max(same) < 0.05, f"The same world in a 1,000-row window should give a PSI well below 0.1 (chapter: 0.015); got {same}."
    shifted = [psi_numeric(ref_spend, make_customers(1000, seed=s, spend_shift=f).monthly_spend.to_numpy(), edges) for s, f in ((21, 1.1), (22, 1.25), (23, 1.5))]
    assert shifted[0] < shifted[1] < shifted[2], f"A bigger shift in spend must give a bigger PSI; got {shifted}."
    assert shifted[2] > 0.4, f"Spend +50% is a major shift (chapter: +25% gives 0.23); got {shifted[2]:.3f}."
