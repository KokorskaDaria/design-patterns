from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HouseFeatures(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra="forbid")

    OverallQual: int = Field(ge=1, le=10)
    GrLivArea: float = Field(gt=0)
    FirstFlrSF: float = Field(ge=0)
    TotalBsmtSF: float = Field(ge=0)
    GarageCars: float = Field(ge=0)
    YearBuilt: int = Field(ge=1800, le=2010)
    YrSold: int = Field(ge=2006, le=2010)
    FullBath: int = Field(ge=0)
    TotRmsAbvGrd: int = Field(ge=0)
    Neighborhood: str
    KitchenQual: Literal["Ex", "Gd", "TA", "Fa", "Po"]
    CentralAir: Literal["Y", "N"]


class PredictionResponse(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    prediction: float
    currency: Literal["USD"] = "USD"
    model_version: str
