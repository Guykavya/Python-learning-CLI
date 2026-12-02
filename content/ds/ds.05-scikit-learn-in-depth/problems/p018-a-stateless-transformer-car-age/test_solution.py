import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline

from solution import CarAge


def raw():
    return pd.DataFrame({"year": [2019, 2024, 2025, 2010], "mileage_km": [46100.0, 3000.0, 500.0, np.nan]}, index=[10, 11, 12, 13])


def test_values_and_index():
    out = CarAge(2024).fit(raw()).transform(raw())
    assert isinstance(out, pd.DataFrame) and list(out.columns) == ["age", "km_per_year"], "return a DataFrame with the columns age and km_per_year."
    assert list(out.index) == [10, 11, 12, 13], "keep the index of the input."
    assert out["age"].tolist() == [5, 0, 0, 14], "age = reference_year - year, never below 0 (a car of 2025 is 0, not -1)."
    assert out["km_per_year"].iloc[0] == 9220.0, "46100 km / 5 years = 9220."
    assert out["km_per_year"].iloc[1] == 3000.0 and out["km_per_year"].iloc[2] == 500.0, "when the age is 0 divide by 1, not by 0."
    assert np.isnan(out["km_per_year"].iloc[3]), "a missing mileage stays missing."


def test_the_reference_year_is_a_parameter():
    a = CarAge(2024).fit_transform(raw())["age"].tolist()
    b = CarAge(reference_year=2030).fit_transform(raw())["age"].tolist()
    assert b[0] == a[0] + 6, "the age must depend on the reference_year parameter."


def test_estimator_contract():
    t = CarAge(2031)
    assert t.get_params() == {"reference_year": 2031}, "__init__ must store the argument under the same name and nothing else."
    c = clone(t)
    assert c.reference_year == 2031 and c is not t, "clone must work (it needs get_params)."
    assert t.set_params(reference_year=2000) is t and t.reference_year == 2000, "set_params must change the stored attribute and return the estimator itself."
    assert t.fit(raw()) is t, "fit returns self."
    assert list(t.get_feature_names_out()) == ["age", "km_per_year"], "get_feature_names_out lists the two output names."


def test_works_inside_a_pipeline(cars):
    ct = ColumnTransformer([("age", make_pipeline(CarAge(2024), SimpleImputer(strategy="median")), ["year", "mileage_km"])])
    pipe = make_pipeline(ct, Ridge()).fit(cars, cars["price_lakh"])
    assert np.isfinite(pipe.predict(cars.iloc[:5])).all(), "the transformer must work inside Pipeline/ColumnTransformer."
