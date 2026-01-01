"""Weighted voting ensemble for model predictions."""

from __future__ import annotations

from typing import Iterable

from models import ModelPrediction


class EnsembleAggregator:
    def combine(self, predictions: Iterable[ModelPrediction]) -> ModelPrediction:
        up_weight = 0.0
        down_weight = 0.0
        collected = list(predictions)
        for pred in collected:
            if pred.prediction.upper() == "UP":
                up_weight += pred.confidence
            else:
                down_weight += pred.confidence

        final_direction = "UP" if up_weight >= down_weight else "DOWN"
        total = up_weight + down_weight or 1.0
        confidence = abs(up_weight - down_weight) / total
        return ModelPrediction(
            model_name="Ensemble",
            prediction=final_direction,
            confidence=round(float(confidence), 4),
            reasoning=f"up={up_weight:.3f}, down={down_weight:.3f}",
        )
