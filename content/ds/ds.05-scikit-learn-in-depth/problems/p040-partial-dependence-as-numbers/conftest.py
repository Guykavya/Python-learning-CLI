import numpy as np
import pandas as pd
import pytest


def make_listings(n=4000, seed=0):
    r = np.random.default_rng(seed)
    brands = {"Maruti": 6.0, "Hyundai": 8.0, "Honda": 9.5, "Toyota": 14.0, "Tata": 7.0, "BMW": 38.0}
    model_effect = {(b, k): float(np.exp(r.normal(0, 0.22))) for b in brands for k in range(6)}   # 36 car models
    brand = r.choice(list(brands), n, p=[.28, .22, .14, .14, .14, .08])
    model_no = r.integers(0, 6, n)
    model = np.array([f"{b[:3].upper()}-{k}" for b, k in zip(brand, model_no)])
    year = r.integers(2008, 2024, n)
    age = 2024 - year
    mileage = np.clip(age * r.normal(11000, 3500, n) + r.normal(2000, 1500, n), 500, None).round(-2)
    fuel = r.choice(["petrol", "diesel", "hybrid", "electric"], n, p=[.50, .36, .08, .06])
    trans = r.choice(["manual", "automatic"], n, p=[.62, .38])
    engine = np.where(fuel == "electric", np.nan, r.choice([800, 1000, 1200, 1500, 2000, 2500], n)).astype(float)
    owners = np.clip(r.poisson(0.6 + 0.12 * age, n) + 1, 1, 5)
    city = r.choice(["Delhi", "Mumbai", "Pune", "Bengaluru", "Chennai", "Jaipur", "Lucknow", "Indore"], n)
    day = r.integers(0, 540, n)
    listed_on = (pd.Timestamp("2023-01-01") + pd.to_timedelta(day, unit="D")).strftime("%Y-%m-%d")
    accident = r.random(n) < 0.14
    service = r.random(n) < 0.45
    desc = np.array([" ".join(filter(None, [
        "accident history repaired" if a else "no accident", "full service record" if s else "", "single owner" if o == 1 else "",
        r.choice(["good condition", "minor scratches", "new tyres", "AC works well", "like new", ""])]))
        for a, s, o in zip(accident, service, owners)])
    base_price = np.array([brands[b] for b in brand]) * np.array([model_effect[(b, k)] for b, k in zip(brand, model_no)])
    fuel_f = pd.Series(fuel).map({"petrol": 1.0, "diesel": 1.07, "hybrid": 1.25, "electric": 1.45}).to_numpy()
    price = (base_price * np.exp(-0.085 * age - 0.0000022 * mileage) * fuel_f * np.where(trans == "automatic", 1.08, 1.0)
             * 0.96 ** (owners - 1) * np.where(accident, 0.88, 1.0) * np.where(service, 1.04, 1.0) * np.exp(r.normal(0, 0.09, n)))
    asking = price * np.exp(r.normal(0, 0.12, n))                     # sellers ask more or less than the fair price
    p_sold = 1 / (1 + np.exp(-(0.3 - 12.0 * np.log(asking / price) - 0.02 * age)))
    sold = (r.random(n) < p_sold).astype(int)
    df = pd.DataFrame(dict(brand=brand, model=model, year=year, mileage_km=mileage, fuel=fuel, transmission=trans,
                           engine_cc=engine, owners=owners, city=city, listed_on=listed_on, description=desc,
                           asking_lakh=asking.round(2), price_lakh=price.round(2), sold_30d=sold))
    # missing values: mileage is missing more often for old cars (informative), engine is missing for electric (structural) and randomly
    miss_m = r.random(n) < (0.03 + 0.012 * age)
    df.loc[miss_m, "mileage_km"] = np.nan
    df.loc[r.random(n) < 0.03, "engine_cc"] = np.nan
    df.loc[r.random(n) < 0.02, "transmission"] = None
    return df


from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = ["year", "mileage_km", "owners"]
CAT = ["brand", "fuel"]


def make_pipe():
    num = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    cat = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    return make_pipeline(ColumnTransformer([("num", num, NUM), ("cat", cat, CAT)]), Ridge(alpha=1.0))


@pytest.fixture(scope="module")
def fitted():
    cars = make_listings(900, seed=4)
    X, y = cars[NUM + CAT], cars["price_lakh"]
    return make_pipe().fit(X.iloc[:700], y.iloc[:700]), X.iloc[700:], y.iloc[700:]
