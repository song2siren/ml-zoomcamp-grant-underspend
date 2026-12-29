"""Web service that estimates how likely a grant is to be underspent."""

import pickle
from datetime import date
from typing import Literal

import pandas as pd
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field, model_validator

from features import add_features, to_dicts

with open("model.bin", "rb") as f_in:
    saved = pickle.load(f_in)

pipeline = saved["pipeline"]
main_sectors = saved["main_sectors"]
average_rate = saved["average_rate"]


class Grant(BaseModel):
    enterprise_size: Literal["Micro/Small", "Medium", "Large", "Academic", "PSO", "RTO", "Catapult", "Unknown"]
    product_type: str = Field(examples=["Collaborative R&D"])
    sector: str = Field(examples=["Manufacturing, Materials & Mobility"])
    region: str = Field(examples=["South West"])
    is_lead: Literal["Yes", "No"]
    iscf: Literal["Yes", "No"] = "No"
    award_offered: float = Field(gt=0, examples=[150000])
    total_costs: float = Field(gt=0, examples=[300000])
    start_date: date = Field(examples=["2025-04-01"])
    end_date: date = Field(examples=["2027-03-31"])
    partners: int = Field(ge=1, examples=[4])

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class PredictResponse(BaseModel):
    underspend_probability: float
    average_probability: float
    times_average: float
    risk_level: Literal["lower than average", "about average", "higher than average"]


app = FastAPI(title="grant-underspend-predictor")


def predict_single(grant):
    df = pd.DataFrame([grant])
    df["start_date"] = pd.to_datetime(df["start_date"])
    df["end_date"] = pd.to_datetime(df["end_date"])
    df = add_features(df, main_sectors)
    return float(pipeline.predict_proba(to_dicts(df))[0, 1])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(grant: Grant) -> PredictResponse:
    probability = predict_single(grant.model_dump())
    ratio = probability / average_rate

    if ratio >= 1.5:
        level = "higher than average"
    elif ratio <= 0.67:
        level = "lower than average"
    else:
        level = "about average"

    return PredictResponse(
        underspend_probability=round(probability, 3),
        average_probability=round(average_rate, 3),
        times_average=round(ratio, 2),
        risk_level=level,
    )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9696)
