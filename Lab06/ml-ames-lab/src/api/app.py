from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Body, Depends, FastAPI, HTTPException

from src.api.deps import get_service
from src.api.schemas import HouseFeatures, PredictionResponse
from src.config import load_config
from src.repository.local import LocalModelRepository
from src.services.prediction_service import PredictionService


def create_app(repository=None, version=None):
    repository = repository if repository is not None else LocalModelRepository()
    version = version if version is not None else load_config()["version"]

    @asynccontextmanager
    async def lifespan(app):
        try:
            app.state.service = PredictionService(repository, version)
        except FileNotFoundError:
            app.state.service = None
        yield

    app = FastAPI(title="Ames Housing Price API", lifespan=lifespan)
    app.state.service = None

    @app.get("/health")
    def health():
        return {"status": "ok", "model_loaded": app.state.service is not None}

    @app.get("/model/info")
    def model_info(service: PredictionService = Depends(get_service)):
        return service.metadata

    @app.get("/features")
    def features(service: PredictionService = Depends(get_service)):
        return service.schema

    @app.post("/predict", response_model=PredictionResponse)
    def predict(payload: HouseFeatures, service: PredictionService = Depends(get_service)):
        try:
            price = service.predict_one(payload.model_dump())
        except ValueError as error:
            raise HTTPException(status_code=500, detail="Prediction failed") from error
        return PredictionResponse(prediction=price, model_version=service.version)

    @app.post("/predict/batch", response_model=list[PredictionResponse])
    def predict_batch(
        payload: Annotated[list[HouseFeatures], Body(min_length=1, max_length=100)],
        service: PredictionService = Depends(get_service),
    ):
        try:
            prices = service.predict_many([item.model_dump() for item in payload])
        except ValueError as error:
            raise HTTPException(status_code=500, detail="Prediction failed") from error
        return [PredictionResponse(prediction=price, model_version=service.version) for price in prices]

    return app


app = create_app()
