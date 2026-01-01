"""Technical indicator calculations used by the prediction engine."""

from __future__ import annotations

from typing import Dict, Mapping

import numpy as np
import pandas as pd


class TechnicalAnalyzer:
    """Calculates standard indicators from OHLCV frames."""

    def __init__(self) -> None:
        self._ema_cache: Dict[str, pd.Series] = {}

    def build_feature_snapshot(self, frames: Mapping[str, pd.DataFrame]) -> Dict[str, Dict[str, float]]:
        """Return the most recent indicator snapshot for each timeframe."""

        snapshot: Dict[str, Dict[str, float]] = {}
        for interval, frame in frames.items():
            if frame.empty:
                continue
            enriched = self._enrich_frame(frame.copy())
            latest = enriched.iloc[-1]
            snapshot[interval] = {
                "close": float(latest["close"]),
                "rsi": float(latest.get("rsi", np.nan)),
                "macd": float(latest.get("macd", np.nan)),
                "macd_signal": float(latest.get("macd_signal", np.nan)),
                "bollinger_upper": float(latest.get("bollinger_upper", np.nan)),
                "bollinger_lower": float(latest.get("bollinger_lower", np.nan)),
                "ema_5": float(latest.get("ema_5", np.nan)),
                "ema_10": float(latest.get("ema_10", np.nan)),
                "ema_25": float(latest.get("ema_25", np.nan)),
                "volume": float(latest.get("volume", np.nan)),
            }

        if "1m" in frames:
            latest_interval = frames["1m"]
        else:
            latest_interval = next(iter(frames.values())) if frames else pd.DataFrame()
        latest_price = float(latest_interval.iloc[-1]["close"]) if not latest_interval.empty else np.nan

        return {
            "current_price": latest_price,
            "intervals": snapshot,
        }

    def _enrich_frame(self, frame: pd.DataFrame) -> pd.DataFrame:
        frame.sort_index(inplace=True)
        frame["ema_5"] = self._ema(frame["close"], 5)
        frame["ema_10"] = self._ema(frame["close"], 10)
        frame["ema_25"] = self._ema(frame["close"], 25)
        frame["rsi"] = self._rsi(frame["close"], period=14)
        macd_frame = self._macd(frame["close"], fast=12, slow=26, signal=9)
        frame[["macd", "macd_signal"]] = macd_frame
        upper, lower = self._bollinger(frame["close"], window=20, num_std=2)
        frame["bollinger_upper"] = upper
        frame["bollinger_lower"] = lower
        return frame

    @staticmethod
    def _ema(series: pd.Series, span: int) -> pd.Series:
        return series.ewm(span=span, adjust=False).mean()

    @staticmethod
    def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
        delta = series.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()

        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        return rsi.fillna(50)

    @staticmethod
    def _macd(series: pd.Series, fast: int, slow: int, signal: int) -> pd.DataFrame:
        ema_fast = series.ewm(span=fast, adjust=False).mean()
        ema_slow = series.ewm(span=slow, adjust=False).mean()
        macd = ema_fast - ema_slow
        macd_signal = macd.ewm(span=signal, adjust=False).mean()
        return pd.DataFrame({"macd": macd, "macd_signal": macd_signal})

    @staticmethod
    def _bollinger(series: pd.Series, window: int, num_std: int) -> tuple[pd.Series, pd.Series]:
        rolling_mean = series.rolling(window=window).mean()
        rolling_std = series.rolling(window=window).std()
        upper = rolling_mean + num_std * rolling_std
        lower = rolling_mean - num_std * rolling_std
        return upper, lower
