import numpy as np
import pandas as pd
import pytest

from solution import data_checks


def test_clean_data_passes(clean):
    assert data_checks(clean) == [], f"The generated customers are clean; got {data_checks(clean)}."
    assert data_checks(make_other()) == [], "Another clean sample must pass too."


def make_other():
    from conftest import make_customers
    return make_customers(2000, seed=8)


def test_a_missing_column_is_the_only_report(clean):
    got = data_checks(clean.rename(columns={"region": "area"}))
    assert got == ["schema: missing columns ['region']"], f"A missing column returns ONLY the schema message, with the sorted names; got {got}."
    got = data_checks(clean.drop(columns=["plan", "customer_id"]))
    assert got == ["schema: missing columns ['customer_id', 'plan']"], f"Sort the missing names; got {got}."


def test_duplicate_ids(clean):
    got = data_checks(pd.concat([clean, clean.head(300)]))
    assert got == ["duplicate customer ids: 300"], f"The duplicated ids of a bad join: expected one message with 300; got {got}."


def test_null_rate_is_reported_with_the_limit(clean):
    d = clean.assign(monthly_spend=clean.monthly_spend.mask(np.random.default_rng(0).random(len(clean)) < 0.2))
    rate = d.monthly_spend.isna().mean()
    assert data_checks(d) == [f"null rate of monthly_spend is {rate:.0%} (limit 2%)"], f"Expected the null rate of monthly_spend ({rate:.0%}) and the limit; got {data_checks(d)}."
    assert data_checks(d, max_null=0.5) == [], "max_null is a parameter: with a limit of 50% a 20% null rate passes."
    one = clean.assign(region=clean.region.mask(clean.index % 100 == 0))                      # exactly 1%
    assert data_checks(one) == [], "A null rate of 1% is below the limit of 2%: the rule is 'above', not 'at least'."


def test_unknown_plan(clean):
    d = clean.assign(plan=clean.plan.where(clean.index % 50 != 0, "gold"))
    assert data_checks(d) == ["unknown plans: ['gold']"], f"A plan outside basic/standard/premium; got {data_checks(d)}."


def test_values_out_of_range(clean):
    d = clean.assign(tenure_months=clean.tenure_months.where(clean.index != 7, -5.0))
    assert data_checks(d) == [f"tenure_months outside [0, 600]: min -5.00, max {d.tenure_months.max():.2f}"], f"A negative tenure; got {data_checks(d)}."


def test_leakage_and_range_messages_together_and_in_order(clean):
    leak = clean.assign(support_tickets=clean.churned * 10 + np.random.default_rng(1).normal(0, 0.1, len(clean)))
    lo, hi = leak.support_tickets.min(), leak.support_tickets.max()
    got = data_checks(leak)
    corr = leak.support_tickets.corr(leak.churned)
    assert got == [f"support_tickets outside [0, 500]: min {lo:.2f}, max {hi:.2f}", f"support_tickets is almost the target (corr {corr:.2f}): leakage?"], \
        f"Report the range problem (step 4) before the leakage (step 7); got {got}."
    assert data_checks(leak, leak_corr=1.5) == [got[0]], "leak_corr is a parameter: with a limit above 1 no column is 'almost the target'."


def test_churn_rate_has_to_be_plausible(clean):
    d = clean.assign(churned=0)
    got = data_checks(d)
    assert "churn rate 0.0% looks wrong" in got, f"A table where nobody churns is wrong data; got {got}."


def test_the_input_is_not_modified(clean):
    before = clean.copy()
    data_checks(pd.concat([clean, clean.head(10)]))
    data_checks(clean)
    assert clean.equals(before), "Checking must not change the table."
