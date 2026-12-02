import joblib
import pandas as pd


def save(pipe, path):
    joblib.dump(pipe, path)


def predict_one(path, record):
    model = joblib.load(path)
    return float(model.predict(pd.DataFrame([record]))[0])
