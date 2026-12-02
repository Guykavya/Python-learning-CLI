import numpy as np
import pytest
from sklearn.utils import estimator_checks as ec


def run_check(name):
    """Run one of scikit-learn's estimator checks; fail with the check's name."""
    def runner(est):
        fn = getattr(ec, name, None)
        assert fn is not None, f"update the check name: sklearn.utils.estimator_checks has no {name} in this version."
        try:
            fn(type(est).__name__, est)
        except Exception as e:  # noqa: BLE001
            pytest.fail(f"scikit-learn's check {name} failed: {type(e).__name__}: {str(e)[:300]}")
    return runner
