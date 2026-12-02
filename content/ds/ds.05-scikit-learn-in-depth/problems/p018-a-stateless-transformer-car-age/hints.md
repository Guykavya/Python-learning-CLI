## Hint 1

Which two methods does a transformer need at minimum? What must `__init__` do, and what must it **not** do?

## Hint 2

```text
age = (reference_year - X["year"]).clip(lower=0)
km_per_year = X["mileage_km"] / age.clip(lower=1)
return DataFrame({"age": age, "km_per_year": km_per_year}, index=X.index)
```
