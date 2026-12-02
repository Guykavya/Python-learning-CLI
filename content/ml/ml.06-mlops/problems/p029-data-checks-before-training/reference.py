import numpy as np
import pandas as pd

NUM, CAT, TARGET = ["tenure_months", "monthly_spend", "support_tickets"], ["plan", "region"], "churned"
PLANS = ["basic", "standard", "premium"]


def data_checks(d, ref=None, max_null=0.02, leak_corr=0.95):
    """A list of problem descriptions (strings); an empty list means the data passed."""
    problems = []
    missing_cols = set(NUM + CAT + [TARGET, "customer_id"]) - set(d.columns)
    if missing_cols:
        return [f"schema: missing columns {sorted(missing_cols)}"]
    if d.customer_id.duplicated().any():
        problems.append(f"duplicate customer ids: {int(d.customer_id.duplicated().sum())}")
    for c in NUM + CAT:
        nulls = d[c].isna().mean()
        if nulls > max_null:
            problems.append(f"null rate of {c} is {nulls:.0%} (limit {max_null:.0%})")
    for c, (lo, hi) in {"tenure_months": (0, 600), "monthly_spend": (0, 10000), "support_tickets": (0, 500)}.items():
        if d[c].min() < lo or d[c].max() > hi:
            problems.append(f"{c} outside [{lo}, {hi}]: min {d[c].min():.2f}, max {d[c].max():.2f}")
    if not set(d.plan.dropna()) <= set(PLANS):
        problems.append(f"unknown plans: {sorted(set(d.plan.dropna()) - set(PLANS))}")
    if not 0.05 < d[TARGET].mean() < 0.60:
        problems.append(f"churn rate {d[TARGET].mean():.1%} looks wrong")
    for c in NUM:
        if abs(d[c].corr(d[TARGET])) > leak_corr:
            problems.append(f"{c} is almost the target (corr {d[c].corr(d[TARGET]):.2f}): leakage?")
    return problems
