import numpy as np
import pandas as pd

NUM, CAT, TARGET = ["tenure_months", "monthly_spend", "support_tickets"], ["plan", "region"], "churned"
PLANS = ["basic", "standard", "premium"]


def data_checks(d, ref=None, max_null=0.02, leak_corr=0.95):
    """A list of problem descriptions (strings); an empty list means the data passed."""
    return []
