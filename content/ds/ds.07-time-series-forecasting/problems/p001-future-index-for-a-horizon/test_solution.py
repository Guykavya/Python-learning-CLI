import pandas as pd

from solution import future_index


def series(last, n=10):
    return pd.Series(range(n), index=pd.date_range(end=last, periods=n, freq="D"))


def dates(idx):
    return [d.isoformat() for d in idx.date]


def test_starts_the_day_after_the_last_training_date():
    idx = future_index(series("2023-05-10"), 3)
    assert dates(idx) == ["2023-05-11", "2023-05-12", "2023-05-13"], "the first forecast date is the day AFTER the last training date."
    assert isinstance(idx, pd.DatetimeIndex) and len(idx) == 3, "return a pandas DatetimeIndex (for example from pd.date_range) with exactly h dates."


def test_month_and_year_boundaries():
    assert dates(future_index(series("2023-12-30"), 4)) == ["2023-12-31", "2024-01-01", "2024-01-02", "2024-01-03"], "let pandas cross the year boundary."
    assert dates(future_index(series("2023-01-30"), 3)) == ["2023-01-31", "2023-02-01", "2023-02-02"], "the index must cross a month boundary correctly (Jan 31 then Feb 1): use pd.date_range and not manual day arithmetic."


def test_leap_day():
    assert dates(future_index(series("2024-02-28"), 3)) == ["2024-02-29", "2024-03-01", "2024-03-02"], "2024 has a 29 February."
    assert dates(future_index(series("2023-02-28"), 2)) == ["2023-03-01", "2023-03-02"], "2023 does not."


def test_zero_and_long_horizons():
    assert len(future_index(series("2023-05-10"), 0)) == 0, "h = 0 gives an empty index."
    idx = future_index(series("2023-05-10"), 400)
    assert len(idx) == 400 and idx.is_monotonic_increasing and idx.to_series().diff().dropna().eq(pd.Timedelta(days=1)).all(), "one date per day, no gaps."
