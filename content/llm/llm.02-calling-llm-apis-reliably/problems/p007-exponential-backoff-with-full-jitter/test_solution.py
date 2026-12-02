import random
from dataclasses import dataclass

import pytest

from solution import backoff_delay


@dataclass(frozen=True)
class Policy:
    base_delay: float = 0.5
    max_delay: float = 8.0


class Top:
    """An rng whose uniform(a, b) always returns b: shows the ceiling."""
    def uniform(self, a, b):
        return b


def test_the_ceiling_doubles_then_caps():
    assert [backoff_delay(a, Policy(), Top()) for a in range(1, 8)] == [0.5, 1.0, 2.0, 4.0, 8.0, 8.0, 8.0], "ceiling = min(max_delay, base * 2**(attempt-1))."


def test_full_jitter_stays_in_bounds_and_spreads():
    rng = random.Random(0)
    for attempt in range(1, 8):
        ceiling = min(8.0, 0.5 * 2 ** (attempt - 1))
        draws = [backoff_delay(attempt, Policy(), rng) for _ in range(1000)]
        assert all(0.0 <= d <= ceiling for d in draws), f"attempt {attempt}: every wait must be between 0 and {ceiling}."
        assert min(draws) < 0.1 * ceiling and max(draws) > 0.9 * ceiling, "full jitter uses the whole range from 0 to the ceiling."


def test_exactly_one_uniform_draw_from_the_given_rng():
    a, b = random.Random(5), random.Random(5)
    assert backoff_delay(3, Policy(), a) == b.uniform(0.0, 2.0), "draw once with rng.uniform(0.0, ceiling)."
    assert backoff_delay(1, Policy(), a) == b.uniform(0.0, 0.5), "The second call must draw uniform(0.0, 0.5): the ceiling is base x 2 ** (attempt - 1) for attempt 1, and each call draws once from the same rng."


def test_retry_after_is_a_floor():
    assert backoff_delay(1, Policy(), random.Random(0), retry_after=2.0) == 2.0, "the provider asked for 2 s and the jittered wait is below 0.5 s."
    assert backoff_delay(5, Policy(), Top(), retry_after=2.0) == 8.0, "a longer backoff wins over a shorter Retry-After."


def test_attempt_numbers_start_at_one():
    with pytest.raises(ValueError):
        backoff_delay(0, Policy(), Top())
