# Save, load, predict one

Chapter section 12. A model that exists only in the notebook that trained it is not a product. Write two functions:

- `save(pipe, path)`: write the whole fitted pipeline to the file `path` with `joblib.dump`.
- `predict_one(path, record)`: load the file and return the prediction for **one** record (a dict of raw column values, for example `{"year": 2019, "brand": "Hyundai", ...}`) as a plain Python `float`.

The test loads the file in a **fresh Python process** and expects exactly the same number as the process that trained the model.

## Example

```text
save(pipe, "model.joblib")
predict_one("model.joblib", {"year": 2019, "mileage_km": 46100.0, "owners": 2, "brand": "Hyundai", "fuel": "petrol"})
   ->  3.7512...      # a float
```
