import polars as pl

from solution import fill_and_flag


def frame():
    return pl.DataFrame({"id": [1, 2, 3, 4], "score": [4.0, None, 2.5, None]})


def test_flag_is_not_all_null():
    out = fill_and_flag(frame())
    assert out["was_missing"].null_count() == 0, (
        "was_missing is null on some rows: `pl.col(x) == None` is null on every row. Test for missing values with is_null()."
    )


def test_flag_is_boolean():
    out = fill_and_flag(frame())
    assert out.schema["was_missing"] == pl.Boolean, (
        "was_missing must be a Boolean column (True/False), not an integer: remove the cast to Int8."
    )


def test_flag_marks_the_original_nulls():
    out = fill_and_flag(frame())
    assert out["was_missing"].to_list() == [False, True, False, True], (
        "The flag must be True on rows 2 and 4, where the ORIGINAL score was null. "
        "If it is all False you filled first: compute the flag before the fill (or in the same with_columns call)."
    )


def test_scores_are_filled_with_zero():
    out = fill_and_flag(frame())
    assert out["score"].to_list() == [4.0, 0.0, 2.5, 0.0], "Nulls in score must become 0.0, other values stay."
    assert out["score"].null_count() == 0, "No null may be left in score."


def test_columns_and_other_data_untouched():
    out = fill_and_flag(frame())
    assert out.columns == ["id", "score", "was_missing"], "Columns must be id, score, was_missing (the flag last)."
    assert out["id"].to_list() == [1, 2, 3, 4], "Other columns stay as they are."


def test_no_nulls_means_all_false_and_input_unchanged():
    df = pl.DataFrame({"id": [1], "score": [1.0]})
    assert fill_and_flag(df)["was_missing"].to_list() == [False], "A frame without nulls has only False flags."
    src = frame()
    fill_and_flag(src)
    assert src["score"].null_count() == 2 and src.columns == ["id", "score"], "The input frame must not be changed."
