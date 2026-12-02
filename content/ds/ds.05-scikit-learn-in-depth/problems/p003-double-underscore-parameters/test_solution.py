import pytest
from sklearn.base import clone
from sklearn.linear_model import Lasso
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from solution import set_alpha


def test_sets_the_nested_parameter(pipe):
    out = set_alpha(pipe, 10.0)
    assert pipe.get_params()["ridge__alpha"] == 10.0, "use pipe.set_params(ridge__alpha=value): the part before __ is the step name."
    assert pipe.named_steps["ridge"].alpha == 10.0, "the Ridge step inside the pipeline must have the new alpha."
    assert out is pipe, "return the same pipeline object (it is changed in place)."


def test_a_clone_made_before_is_not_changed(pipe):
    before = clone(pipe)
    set_alpha(pipe, 7.5)
    assert before.get_params()["ridge__alpha"] == 1.0, "a clone is an independent copy: it must keep alpha 1.0."


def test_other_parameters_are_untouched(pipe):
    set_alpha(pipe, 3.0)
    assert pipe.get_params()["standardscaler__with_mean"] is True, "only ridge__alpha should change."


def test_unknown_step_raises_value_error():
    other = make_pipeline(StandardScaler(), Lasso())
    with pytest.raises(ValueError):
        set_alpha(other, 1.0)
