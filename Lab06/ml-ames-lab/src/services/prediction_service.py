import math

import pandas as pd

from src.data.loader import prepare_features


# Facade: gives the API a simple interface to the trained pipeline.
class PredictionService:
    def __init__(self, repository, version):
        self.pipeline, self.schema, self.metadata = repository.load(version)
        self.version = version

    def predict_many(self, payloads):
        frame = pd.DataFrame(payloads, columns=self.schema["feature_order"])
        prices = [float(value) for value in self.pipeline.predict(prepare_features(frame))]
        if not all(math.isfinite(price) for price in prices):
            raise ValueError("Model returned a non-finite prediction")
        return [round(price, 2) for price in prices]

    def predict_one(self, payload):
        return self.predict_many([payload])[0]
