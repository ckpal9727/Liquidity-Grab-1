from dataclasses import dataclass
from datetime import datetime
from typing import Literal

@dataclass(frozen=True)
class FairValueGap:
    """
    Immutable representation of a Fair Value Gap (FVG) imbalance zone.
    """
    fvg_type: Literal["BULLISH", "BEARISH"]
    lower_boundary: float
    upper_boundary: float
    candle_index: int
    timestamp: datetime
