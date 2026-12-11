from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.data.loader import CATEGORICAL, NUMERIC
from src.preprocessing.engineer import DERIVED

ZERO_FILL = ["TotalBsmtSF", "GarageCars"]


class RareNeighborhoods(TransformerMixin, BaseEstimator):
    def __init__(self, threshold=0.01):
        self.threshold = threshold

    def fit(self, X, y=None):
        frequencies = X["Neighborhood"].value_counts() / len(X)
        self.rare_ = set(frequencies[frequencies < self.threshold].index)
        return self

    def transform(self, X):
        result = X.copy()
        values = result["Neighborhood"]
        result["Neighborhood"] = values.mask(values.isin(self.rare_), "Other")
        return result


def make_preprocessor(scaler, use_derived):
    columns = NUMERIC + (DERIVED if use_derived else [])
    numeric = ColumnTransformer([
        ("zero", SimpleImputer(strategy="constant", fill_value=0), ZERO_FILL),
        ("median", SimpleImputer(strategy="median"), [c for c in columns if c not in ZERO_FILL]),
    ])
    return ColumnTransformer([
        ("numeric", Pipeline([("fill", numeric), ("scale", scaler)]), columns),
        ("categorical", Pipeline([
            ("fill", SimpleImputer(strategy="most_frequent")),
            ("encode", OneHotEncoder(handle_unknown="ignore")),
        ]), CATEGORICAL),
    ])
