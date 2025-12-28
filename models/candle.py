from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Candle:
    """
    Immutable representation of a single OHLCV candle.
    Strictly restricted to the 6 fields defined in the market data contract.
    """
    timestamp: datetime # UTC candle open time
    open: float
    high: float
    low: float
    close: float
    volume: float
