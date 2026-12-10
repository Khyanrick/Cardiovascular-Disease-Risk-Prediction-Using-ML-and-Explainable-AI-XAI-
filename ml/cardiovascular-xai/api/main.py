
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from api.explainability import ExplainabilityEngine


# -----------------------------------------
# MODEL CONFIGURATION
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "ml" / "models" / "heart_model.pkl"

DATASET_PATH = BASE_DIR / "ml" / "data" / "heart_cleaned.csv"

MODEL_VERSION = "heart-model-v1"


# -----------------------------------------
# GLOBAL VARIABLES
# -----------------------------------------

model_bundle = {}
explainability_engine = None


# -----------------------------------------
# APPLICATION LIFESPAN
# -----------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    global model_bundle
    global explainability_engine

    # 1. Check model file
    if not MODEL_PATH.exists():
        raise RuntimeError(f"Model file not found: {MODEL_PATH}")

    if not DATASET_PATH.exists():
        raise RuntimeError(f"Dataset file not found: {DATASET_PATH}")

    # 2. Load model
    bundle = joblib.load(MODEL_PATH)

    required_keys = {
        "pipeline",
        "calibrated_threshold",
        "feature_names"
    }

    if not required_keys.issubset(bundle.keys()):
        raise RuntimeError("Invalid model bundle structure")

    features = bundle["feature_names"]

    if len(features) != 16:
        raise RuntimeError("Expected exactly 16 model features")

    # 3. Populate model bundle FIRST
    model_bundle = {
        "pipeline": bundle["pipeline"],
        "threshold": float(bundle["calibrated_threshold"]),
        "features": list(features)
    }

    # 4. Initialize explainability SECOND
    explainability_engine = ExplainabilityEngine(
        pipeline=model_bundle["pipeline"],
        feature_names=model_bundle["features"],
        dataset_path=DATASET_PATH
    )

    print("ML model loaded successfully")
    print("Explainability engine initialized successfully")

    # Application runs
    yield

    # 5. Shutdown cleanup
    model_bundle.clear()
    explainability_engine = None

    print("ML service shutdown complete")


# -----------------------------------------
# FASTAPI APPLICATION
# -----------------------------------------

app = FastAPI(
    title="Cardiovascular Prediction API",
    version="1.0.0",
    lifespan=lifespan
)


# -----------------------------------------
# REQUEST VALIDATION
# -----------------------------------------

class PredictionRequest(BaseModel):

    age: int = Field(ge=1, le=120)
    sex: int = Field(ge=0, le=1)
    cp: int = Field(ge=1, le=4)
    trestbps: int = Field(ge=50, le=250)
    chol: int = Field(ge=50, le=600)
    fbs: int = Field(ge=0, le=1)
    restecg: int = Field(ge=0, le=2)
    thalach: int = Field(ge=50, le=250)
    exang: int = Field(ge=0, le=1)
    oldpeak: float = Field(ge=0, le=10)
    slope: int = Field(ge=1, le=3)
    ca: int = Field(ge=0, le=3)
    thal: int = Field(ge=3, le=7)


# -----------------------------------------
# FEATURE PREPARATION
# -----------------------------------------

def prepare_input(data):

    data = data.copy()

    data["rate_pressure_product"] = (
        data["trestbps"] * data["thalach"]
    )

    data["age_chol_ratio"] = (
        data["chol"] / (data["age"] + 1)
    )

    data["ischemic_index"] = (
        data["oldpeak"] * data["exang"]
    )

    input_data = pd.DataFrame([data])

    return input_data[model_bundle["features"]]


# -----------------------------------------
# HEALTH CHECK
# -----------------------------------------

@app.get("/health")
def health_check():

    return {
        "success": True,
        "message": "ML service is running",
        "modelLoaded": bool(model_bundle),
        "explainabilityLoaded": explainability_engine is not None
    }


# -----------------------------------------
# PREDICTION ENDPOINT
# -----------------------------------------

@app.post("/predict")
def predict(request: PredictionRequest):

    if not model_bundle:
        raise HTTPException(
            status_code=503,
            detail="ML model is not available"
        )

    try:

        data = request.model_dump()

        input_data = prepare_input(data)

        pipeline = model_bundle["pipeline"]

        probability = float(
            pipeline.predict_proba(input_data)[0][1]
        )

        threshold = model_bundle["threshold"]

        prediction = int(probability >= threshold)

        return {
            "success": True,
            "data": {
                "probability": probability,
                "riskPercentage": round(probability * 100, 2),
                "threshold": threshold,
                "prediction": prediction,
                "riskLevel": (
                    "HIGH" if prediction == 1 else "LOW"
                ),
                "modelVersion": MODEL_VERSION
            }
        }

    except Exception as error:

        print(f"Prediction error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Prediction could not be generated"
        )


# -----------------------------------------
# EXPLAINABILITY ENDPOINT
# -----------------------------------------

@app.post("/explain")
def explain(request: PredictionRequest):

    if not model_bundle or explainability_engine is None:
        raise HTTPException(
            status_code=503,
            detail="Explainability service is unavailable"
        )

    try:

        data = request.model_dump()

        input_data = prepare_input(data)

        result = explainability_engine.explain(input_data)

        return {
            "success": True,
            "message": "Explanation generated successfully",
            "data": result
        }

    except Exception as error:

        print(f"Explainability error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not generate explanation"
        )
