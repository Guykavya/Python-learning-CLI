## Approach

Save the **whole fitted pipeline**: imputers, encoders and model travel together, so the serving code has no preprocessing to repeat (and no chance to repeat it differently). A record becomes a one-row DataFrame with the **same column names** as in training.

## Code

```python
import joblib
import pandas as pd


def save(pipe, path):
    joblib.dump(pipe, path)


def predict_one(path, record):
    model = joblib.load(path)
    return float(model.predict(pd.DataFrame([record]))[0])
```

## Cost

Loading dominates; in a real service load once at start-up, not per request.

## Another way

Store a small sidecar file with the scikit-learn version, the column names and the training-data fingerprint, and check the version when loading (problem 45). A file saved with one scikit-learn version may not load, or may load wrongly, with another.
