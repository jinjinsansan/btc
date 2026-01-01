"""BingX market data client.

This module provides a thin wrapper around the BingX public market API so the
prediction service can pull the latest OHLCV candles for multiple timeframes.
The implementation intentionally remains lightweight and synchronous to keep
operations transparent within a FastAPI worker. Network calls are wrapped with
timeouts and basic retry logic to make the engine resilient to short outages.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterable, List, Optional

import pandas as pd
import requests


BINGX_BASE_URL = "https://open-api.bingx.com/openApi/spot/v2/market/kline"


@dataclass(frozen=True)
class Candle:
    """Normalized OHLCV candle."""

    open_time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class BingXClient:
    """Simple client for fetching kline data from the BingX public API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        *,
        base_url: str = BINGX_BASE_URL,
        symbol: str = "BTC-USDT",
        timeout: float = 10.0,
        max_retries: int = 2,
    ) -> None:
        self.api_key = api_key or ""
        self.api_secret = api_secret or ""
        self.base_url = base_url
        self.symbol = symbol
        self.timeout = timeout
        self.max_retries = max_retries
        self._cache: Dict[str, tuple[float, pd.DataFrame]] = {}

    def fetch_klines(self, interval: str, limit: int = 500) -> pd.DataFrame:
        """Fetch klines for the given interval as a pandas DataFrame.

        The BingX endpoint returns data in ascending time order. We normalize the
        response into floats so downstream consumers do not worry about string
        conversions.  The results are cached for a short period (5 seconds) to
        avoid hitting the rate limit when multiple models request the same data
        within a single prediction cycle.
        """

        cache_key = f"{self.symbol}:{interval}:{limit}"
        cached = self._cache.get(cache_key)
        now = time.time()
        if cached and now - cached[0] < 5:  # 5 second cache window
            return cached[1].copy()

        params = {
            "symbol": self.symbol,
            "interval": interval,
            "limit": limit,
        }

        last_error: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 2):
            try:
                response = requests.get(self.base_url, params=params, timeout=self.timeout)
                response.raise_for_status()
                payload = response.json()
                data = payload.get("data") or payload.get("result") or []
                if not data:
                    raise ValueError("Empty kline response from BingX")
                frame = self._to_dataframe(data)
                self._cache[cache_key] = (now, frame)
                return frame.copy()
            except Exception as exc:  # noqa: BLE001 - log and retry gracefully
                last_error = exc
                time.sleep(min(0.5 * attempt, 2))

        raise RuntimeError(f"Unable to fetch klines for {interval}: {last_error}")

    def fetch_timeframes(self, intervals: Iterable[str]) -> Dict[str, pd.DataFrame]:
        """Return a mapping of timeframe -> candle DataFrame."""

        return {interval: self.fetch_klines(interval) for interval in intervals}

    @staticmethod
    def _to_dataframe(raw: List[List[str]]) -> pd.DataFrame:
        records: List[Candle] = []
        for point in raw:
            # Documented BingX format: [openTime, open, high, low, close, volume]
            open_time = datetime.fromtimestamp(int(point[0]) / 1000)
            records.append(
                Candle(
                    open_time=open_time,
                    open=float(point[1]),
                    high=float(point[2]),
                    low=float(point[3]),
                    close=float(point[4]),
                    volume=float(point[5]),
                )
            )

        df = pd.DataFrame(records)
        df.set_index("open_time", inplace=True)
        return df
