- **Loading the model inside the request function**: every request pays the loading cost. Load once, outside.
- **`pd.DataFrame([c.dict()])` with the wrong column order**: for a one-hot or scaler pipeline fitted on a DataFrame, columns are
  matched by **name** in current scikit-learn, but a model fitted on arrays silently uses positions. Select `[columns]`.
- **`predict_proba(frame)[0]`** instead of `[:, 1]`: you return the probability of staying (or a whole row).
- **Not converting NumPy floats**: `round(np.float64, 6)` is fine, but returning a NumPy array makes FastAPI fail to encode it. Use
  `float(p)`.
- **A hard-coded threshold of 0.5**: the decision threshold belongs to the model's metadata, so changing it needs no code change.
- **Separate code for the batch route**: it drifts from the single route. Both call one `score` helper.
