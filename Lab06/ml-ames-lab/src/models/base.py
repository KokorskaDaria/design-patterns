from typing import Protocol


# Strategy: the trainer uses this interface for all regression models.
class Regressor(Protocol):
    def fit(self, X, y): ...

    def predict(self, X): ...
