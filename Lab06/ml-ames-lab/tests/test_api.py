import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.api.app import create_app
from src.config import load_config
from src.data.loader import FEATURES
from src.pipeline.trainer import build_pipeline
from src.repository.local import LocalModelRepository

HOUSE = {
    "OverallQual": 7, "GrLivArea": 1710, "FirstFlrSF": 856,
    "TotalBsmtSF": 856, "GarageCars": 2, "YearBuilt": 2003,
    "YrSold": 2008, "FullBath": 2, "TotRmsAbvGrd": 8,
    "Neighborhood": "CollgCr", "KitchenQual": "Gd", "CentralAir": "Y",
}


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    repository = LocalModelRepository(tmp_path_factory.mktemp("artifacts"))
    pipeline = build_pipeline(load_config(), "ridge", "standard", True, False)
    rows = [
        {**HOUSE, "OverallQual": 5, "GrLivArea": 1300, "Neighborhood": "NAmes"},
        HOUSE,
        {**HOUSE, "OverallQual": 9, "GrLivArea": 2200, "Neighborhood": "OldTown",
         "KitchenQual": "Ex", "CentralAir": "N"},
    ]
    pipeline.fit(pd.DataFrame(rows), [150000, 210000, 270000])
    repository.save("test", pipeline, {"feature_order": FEATURES}, {"version": "test"})
    with TestClient(create_app(repository, "test")) as test_client:
        yield test_client


def test_valid_prediction(client):
    response = client.post("/predict", json=HOUSE)
    assert response.status_code == 200
    assert response.json()["prediction"] > 0
    assert response.json()["currency"] == "USD"


def test_missing_field(client):
    payload = {key: value for key, value in HOUSE.items() if key != "Neighborhood"}
    assert client.post("/predict", json=payload).status_code == 422


def test_negative_area(client):
    assert client.post("/predict", json={**HOUSE, "GrLivArea": -1}).status_code == 422


def test_repeated_predictions_match(client):
    first = client.post("/predict", json=HOUSE)
    second = client.post("/predict", json=HOUSE)
    assert first.status_code == second.status_code == 200
    assert first.json() == second.json()


def test_unknown_neighborhood(client):
    assert client.post("/predict", json={**HOUSE, "Neighborhood": "Unknown"}).status_code == 200


def test_batch(client):
    response = client.post("/predict/batch", json=[HOUSE, HOUSE])
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0] == response.json()[1]
    assert client.post("/predict/batch", json=[HOUSE] * 101).status_code == 422


def test_missing_model(tmp_path):
    with TestClient(create_app(LocalModelRepository(tmp_path), "missing")) as client:
        assert client.get("/health").json()["model_loaded"] is False
        assert client.post("/predict", json=HOUSE).status_code == 503
