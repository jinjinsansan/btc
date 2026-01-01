"""Prediction models used by the BTC ensemble engine."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Any, Dict, Optional

try:  # TensorFlow is optional for now
    import tensorflow as tf  # type: ignore
except Exception:  # noqa: BLE001
    tf = None

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - OpenAI is optional in tests
    OpenAI = None  # type: ignore[misc,assignment]


PredictionDirection = str


@dataclass
class ModelPrediction:
    model_name: str
    prediction: PredictionDirection
    confidence: float
    reasoning: Optional[str] = None

    def as_dict(self) -> Dict[str, Any]:
        return {
            "model": self.model_name,
            "prediction": self.prediction,
            "confidence": round(float(self.confidence), 4),
            "reasoning": self.reasoning,
        }


class TIRBModel:
    """Rule-based technical indicator model."""

    name = "TIRBModel"

    def predict(self, features: Dict[str, Any]) -> ModelPrediction:
        intervals = features.get("intervals", {})
        five = intervals.get("5m", {})
        fifteen = intervals.get("15m", {})

        up = 0
        down = 0

        rsi_15 = fifteen.get("rsi")
        if rsi_15 is not None:
            if rsi_15 < 40:
                up += 1
            elif rsi_15 > 60:
                down += 1

        macd = fifteen.get("macd")
        macd_signal = fifteen.get("macd_signal")
        if macd is not None and macd_signal is not None:
            if macd > macd_signal:
                up += 1
            elif macd < macd_signal:
                down += 1

        close_5 = five.get("close")
        boll_up = five.get("bollinger_upper")
        boll_low = five.get("bollinger_lower")
        if close_5 is not None and boll_low is not None and close_5 < boll_low:
            up += 1
        if close_5 is not None and boll_up is not None and close_5 > boll_up:
            down += 1

        ema5 = five.get("ema_5")
        ema25 = five.get("ema_25")
        if ema5 is not None and ema25 is not None:
            if ema5 > ema25:
                up += 1
            elif ema5 < ema25:
                down += 1

        score = up - down
        total_rules = 6
        confidence = min(1.0, abs(score) / total_rules * 1.2)
        prediction = "UP" if score >= 0 else "DOWN"

        return ModelPrediction(
            model_name=self.name,
            prediction=prediction,
            confidence=max(confidence, 0.1),
            reasoning=f"up_score={up}, down_score={down}",
        )


class LLMAnalysisModel:
    """LLM-backed analysis of textualized indicator summaries."""

    name = "LLMAnalysisModel"

    def __init__(self, api_key: Optional[str], model: str = "gpt-4o-mini") -> None:
        self.model = model
        self.enabled = bool(api_key and OpenAI)
        self.client = OpenAI(api_key=api_key) if self.enabled else None

    def predict(self, features: Dict[str, Any]) -> ModelPrediction:
        if not self.enabled or self.client is None:
            return self._heuristic_predict(features, reason="LLM disabled")

        prompt = self._build_prompt(features)
        try:
            response = self.client.responses.create(
                model=self.model,
                input=[
                    {
                        "role": "system",
                        "content": "You are an assistant that outputs either UP or DOWN.",
                    },
                    {"role": "user", "content": prompt},
                ],
            )
            text_chunks = []
            for item in response.output or []:
                for chunk in item.content or []:
                    if chunk.type == "output_text":
                        text_chunks.append(chunk.text)
            combined = " ".join(text_chunks).strip()
            match = re.search(r"(UP|DOWN|上昇|下降)", combined, re.I)
            if match:
                raw_direction = match.group(1).upper()
                direction = "UP" if raw_direction in {"UP", "上昇"} else "DOWN"
            else:
                direction = "UP"

            confidence = self._parse_confidence(combined)
            return ModelPrediction(
                model_name=self.name,
                prediction=direction,
                confidence=confidence,
                reasoning=combined[:4000],
            )
        except Exception as exc:  # noqa: BLE001
            return self._heuristic_predict(features, reason=f"LLM fallback: {exc}")

    @staticmethod
    def _parse_confidence(text: str) -> float:
        level_map = {"高": 0.9, "中": 0.6, "低": 0.3, "HIGH": 0.9, "MEDIUM": 0.6, "LOW": 0.3}
        for label, score in level_map.items():
            if label in text.upper():
                return score
        number_match = re.search(r"(0(?:\.\d+)?|1(?:\.0+)?)", text)
        if number_match:
            number = float(number_match.group(1))
            return max(0.1, min(number, 1.0))
        return 0.55

    def _heuristic_predict(self, features: Dict[str, Any], reason: str) -> ModelPrediction:
        intervals = features.get("intervals", {})
        fifteen = intervals.get("15m", {})
        macd = fifteen.get("macd", 0)
        direction = "UP" if macd >= 0 else "DOWN"
        confidence = 0.6 if macd >= 0 else 0.4
        return ModelPrediction(self.name, direction, confidence, reasoning=reason)

    @staticmethod
    def _build_prompt(features: Dict[str, Any]) -> str:
        current_price = features.get("current_price")
        intervals = features.get("intervals", {})
        lines = ["最新のBTC/USDT市場データ:"]
        lines.append(f"- 現在価格: {current_price}")
        for interval, stats in intervals.items():
            lines.append(f"- {interval} 指標: {stats}")
        lines.append("10分後の価格が上昇か下降かを予測し、確信度(高/中/低)を添えてください。")
        return "\n".join(lines)


class CNNLSTMModel:
    """Lightweight placeholder CNN-LSTM hybrid model.

    In production this class would load a trained TensorFlow SavedModel. ここでは
    TensorFlowが存在しない環境でも動作するロジックを用意し、主要な入力特徴量
    (短期/長期EMAの乖離やRSI) を使った確率的な推論を行う。
    """

    name = "CNNLSTMModel"

    def __init__(self, model_path: Optional[str] = None) -> None:
        self.model_path = model_path or os.getenv("CNN_LSTM_MODEL_PATH")
        self.enabled = bool(self.model_path and tf is not None)
        self.model = None
        if self.enabled:
            try:
                self.model = tf.keras.models.load_model(self.model_path)
            except Exception:  # noqa: BLE001
                self.enabled = False

    def predict(self, features: Dict[str, Any]) -> ModelPrediction:
        intervals = features.get("intervals", {})
        five = intervals.get("5m", {})
        fifteen = intervals.get("15m", {})
        rsi = fifteen.get("rsi", 50)
        ema5 = five.get("ema_5", five.get("close", 0))
        ema25 = five.get("ema_25", five.get("close", 0))
        ema_spread = (ema5 - ema25) / ema25 if ema25 else 0

        if self.enabled and self.model is not None:
            # Placeholder tensor shaped as (1, n_features)
            import numpy as np

            inputs = np.array([[rsi, ema_spread]])
            output = self.model.predict(inputs, verbose=0)
            prob_up = float(output[0][0]) if output.size else 0.5
        else:
            prob_up = self._soft_decision(rsi, ema_spread)

        prediction = "UP" if prob_up >= 0.5 else "DOWN"
        confidence = prob_up if prob_up >= 0.5 else 1 - prob_up
        return ModelPrediction(self.name, prediction, float(confidence), reasoning=f"prob_up={prob_up:.3f}")

    @staticmethod
    def _soft_decision(rsi: float, ema_spread: float) -> float:
        prob = 0.5
        prob += (rsi - 50) / 100
        prob += ema_spread * 2
        return max(0.05, min(prob, 0.95))
