import pandas as pd
from sklearn.datasets import fetch_openml

NUMERIC = [
    "OverallQual", "GrLivArea", "FirstFlrSF", "TotalBsmtSF", "GarageCars",
    "YearBuilt", "YrSold", "FullBath", "TotRmsAbvGrd",
]
CATEGORICAL = ["Neighborhood", "KitchenQual", "CentralAir"]
FEATURES = NUMERIC + CATEGORICAL


def prepare_features(frame):
    features = frame[FEATURES].copy()
    features[NUMERIC] = features[NUMERIC].astype(float)
    features[CATEGORICAL] = features[CATEGORICAL].astype(object).fillna(float("nan"))
    return features


def load_data(csv_path=None):
    if csv_path:
        frame = pd.read_csv(csv_path)
    else:
        frame = fetch_openml(data_id=42165, as_frame=True).frame
    frame = frame.rename(columns={"1stFlrSF": "FirstFlrSF"})
    return prepare_features(frame), frame["SalePrice"].astype(float)
