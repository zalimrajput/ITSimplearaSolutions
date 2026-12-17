from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from sklearn.pipeline import Pipeline

if __package__:
    from .chart_assets import CHARTS
    from .feature_engineering import engineer_features
    from .features import build_feature_catalog, serialize_feature_catalog
else:
    from chart_assets import CHARTS
    from feature_engineering import engineer_features
    from features import build_feature_catalog, serialize_feature_catalog


BACKEND_DIR = Path(__file__).resolve().parent
MODEL_PATH = BACKEND_DIR / "model" / "baseline_pipeline.joblib"
CHARTS_DIR = BACKEND_DIR / "static" / "charts"
CHART_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

PIPELINE: Pipeline = joblib.load(MODEL_PATH)
MODEL_FEATURES = [str(name) for name in PIPELINE.feature_names_in_]
FEATURE_CATALOG = build_feature_catalog(PIPELINE)
EXPECTED_MODEL_FEATURES = [
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "Lagging_Current_Power_Factor",
    "Leading_Current_Power_Factor",
    "NSM",
    "Day_of_week",
    "Load_Type",
    "Hour",
    "Month",
    "Is_Weekend",
    "Power_Factor_Ratio",
]

LoadType = Literal["Light_Load", "Maximum_Load", "Medium_Load"]


class PredictionInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True, allow_inf_nan=False)

    date: datetime
    lagging_current_reactive_power_kvarh: float = Field(
        alias="Lagging_Current_Reactive.Power_kVarh", ge=0
    )
    leading_current_reactive_power_kvarh: float = Field(
        alias="Leading_Current_Reactive_Power_kVarh", ge=0
    )
    lagging_current_power_factor: float = Field(
        alias="Lagging_Current_Power_Factor", ge=0, le=100
    )
    leading_current_power_factor: float = Field(
        alias="Leading_Current_Power_Factor", ge=0, le=100
    )
    nsm: int = Field(alias="NSM", ge=0, le=86399)
    load_type: LoadType = Field(alias="Load_Type")


if MODEL_FEATURES != EXPECTED_MODEL_FEATURES:
    raise RuntimeError(
        "The saved model feature order does not match the feature engineering "
        f"contract. Model: {MODEL_FEATURES}; expected: {EXPECTED_MODEL_FEATURES}."
    )

CHARTS_DIR.mkdir(parents=True, exist_ok=True)


app = FastAPI(
    title="Steel Industry Energy API",
    description="Model-backed dashboard and energy consumption prediction API.",
    version="1.0.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.mount("/charts", StaticFiles(directory=CHARTS_DIR), name="charts")


@app.get("/")
def home() -> dict[str, object]:
    return {
        "name": "Steel Industry Energy API",
        "description": "Dashboard data and predictions from the saved baseline pipeline.",
        "endpoints": {
            "health": "/health",
            "features": "/features",
            "dashboard": "/dashboard",
            "prediction": "/predict",
            "documentation": "/docs",
        },
    }


@app.get("/health")
def health() -> dict[str, object]:
    return {"status": "ok", "model_loaded": True}


@app.get("/features")
def features() -> list[dict[str, object]]:
    return serialize_feature_catalog(PIPELINE)


@app.get("/dashboard")
def dashboard() -> dict[str, object]:
    missing_charts = [
        chart["file"]
        for chart in CHARTS
        if not (CHARTS_DIR / chart["file"]).is_file()
    ]
    if missing_charts:
        raise FileNotFoundError(
            f"Dashboard chart files are missing from {CHARTS_DIR}: {missing_charts}"
        )

    chart_metadata = {chart["file"]: chart for chart in CHARTS}
    uploaded_charts = [
        path
        for path in CHARTS_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in CHART_IMAGE_EXTENSIONS
    ]
    charts = [
        {**chart, "image_url": f"/charts/{chart['file']}"}
        for chart in CHARTS
    ]
    charts.extend(
        {
            "file": path.name,
            "title": path.stem.replace("_", " ").replace("-", " ").title(),
            "description": "Uploaded chart image.",
            "image_url": f"/charts/{path.name}",
        }
        for path in sorted(uploaded_charts, key=lambda item: item.name.lower())
        if path.name not in chart_metadata
    )

    return {
        "metrics": [
            {
                "label": "Data source",
                "value": "Steel_industry_data.csv",
                "detail": "Charts are pre-generated from actual dataset values",
            },
            {
                "label": "Hourly profile",
                "value": "24 hours",
                "detail": "Average observed energy use by hour",
            },
            {
                "label": "Load categories",
                "value": "3 types",
                "detail": "Observed Light, Medium, and Maximum load",
            },
        ],
        "charts": charts,
        "notice": (
            "All three PNG charts are generated from actual Steel_industry_data.csv "
            "values and served from backend/static/charts."
        ),
    }


@app.post("/predict")
def predict(request: PredictionInput) -> dict[str, float | str]:
    engineered_values = engineer_features(request.model_dump(by_alias=True))
    input_frame = pd.DataFrame([engineered_values], columns=MODEL_FEATURES)
    prediction = float(PIPELINE.predict(input_frame)[0])
    return {
        "prediction": prediction,
        "unit": "kWh",
        "model": type(PIPELINE.named_steps["model"]).__name__,
    }
