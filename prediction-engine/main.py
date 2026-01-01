"""FastAPI application exposing the BTC prediction engine."""

from __future__ import annotations

import asyncio
import logging
import os
from datetime import datetime, timezone
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from bingx_client import BingXClient
from ensemble import EnsembleAggregator
from models import CNNLSTMModel, LLMAnalysisModel, ModelPrediction, TIRBModel
from technical_analyzer import TechnicalAnalyzer


load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PredictionRequest(BaseModel):
    symbol: str = Field(default="BTC-USDT", description="Trading pair symbol")
    intervals: List[str] = Field(default_factory=lambda: ["1m", "5m", "15m"])


class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    generated_at: datetime
    snapshot: dict
    breakdown: List[dict]


class PredictionService:
    def __init__(self) -> None:
        bingx_api_key = os.getenv("BINGX_API_KEY")
        bingx_api_secret = os.getenv("BINGX_API_SECRET")
        self.client = BingXClient(api_key=bingx_api_key, api_secret=bingx_api_secret)
        self.analyzer = TechnicalAnalyzer()
        self.models = [
            TIRBModel(),
            LLMAnalysisModel(api_key=os.getenv("OPENAI_API_KEY")),
            CNNLSTMModel(model_path=os.getenv("CNN_LSTM_MODEL_PATH")),
        ]
        self.ensemble = EnsembleAggregator()

    async def predict(self, symbol: str, intervals: List[str]) -> tuple[ModelPrediction, List[ModelPrediction], dict]:
        self.client.symbol = symbol
        frames = await asyncio.to_thread(self.client.fetch_timeframes, intervals)
        features = self.analyzer.build_feature_snapshot(frames)
        predictions: List[ModelPrediction] = []
        for model in self.models:
            prediction = await asyncio.to_thread(model.predict, features)
            predictions.append(prediction)

        final_prediction = self.ensemble.combine(predictions)
        return final_prediction, predictions, features


service = PredictionService()

app = FastAPI(title="BTC Prediction Engine", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "timestamp": datetime.now(timezone.utc)}


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest) -> PredictionResponse:
    try:
        final_prediction, breakdown, snapshot = await service.predict(request.symbol, request.intervals)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return PredictionResponse(
        prediction=final_prediction.prediction,
        confidence=round(float(final_prediction.confidence), 4),
        generated_at=datetime.now(timezone.utc),
        snapshot=snapshot,
        breakdown=[pred.as_dict() for pred in breakdown],
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
