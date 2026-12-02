from dataclasses import dataclass

import pytest

from solution import call_cost


@dataclass(frozen=True)
class Price:
    input_per_m: float
    output_per_m: float
    cached_input_per_m: float = None


SMALL = Price(1.0, 5.0, 0.1)
MEDIUM = Price(3.0, 15.0, 0.3)


def test_hand_checked_costs():
    assert call_cost(2200, 250, SMALL) == pytest.approx(0.00345, rel=1e-9), "(2200 x 1 + 250 x 5) / 1e6: prices are per MILLION tokens."
    assert call_cost(2200, 250, MEDIUM) == pytest.approx(0.01035, rel=1e-9), "Check that the MEDIUM prices are used: the cost is (input x input price + output x output price) / 1e6."
    assert call_cost(0, 0, SMALL) == 0.0, "Zero tokens must cost exactly 0.0."


def test_cached_tokens_use_the_cached_rate_and_are_not_billed_twice():
    assert call_cost(1000, 100, SMALL, 500) == pytest.approx(0.00105, rel=1e-9), "500 fresh at 1.0, 500 cached at 0.1, 100 output at 5.0."
    assert call_cost(1000, 0, SMALL, 1000) == pytest.approx(1e-4, rel=1e-9), "everything cached: 1000 x 0.1 / 1e6; the full price must not be charged as well."
    assert call_cost(1000, 100, SMALL, 500) < call_cost(1000, 100, SMALL), "caching makes the call cheaper."


def test_no_cached_price_means_full_price():
    plain = Price(1.0, 5.0)
    assert call_cost(1000, 100, plain, 900) == pytest.approx(call_cost(1000, 100, plain), rel=1e-12), "a model without a cached rate bills cached tokens at the full input rate."


def test_output_tokens_cost_more_than_input_tokens():
    assert call_cost(0, 1000, SMALL) == pytest.approx(5 * call_cost(1000, 0, SMALL), rel=1e-12), "Output tokens cost 5 times more than input tokens for SMALL: use the output price for output tokens, not the input price."


def test_impossible_counts():
    for args in [(100, 10, SMALL, 200), (-1, 10, SMALL), (100, -1, SMALL), (100, 10, SMALL, -5)]:
        with pytest.raises(ValueError):
            call_cost(*args)
