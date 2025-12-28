from dataclasses import dataclass
from datetime import datetime
from typing import Literal

@dataclass(frozen=True)
class LiquiditySweep:
    """
    Immutable representation of a detected liquidity sweep (stop-hunt).
    """
    sweep_direction: Literal["LONG", "SHORT"]
    candle_index: int
    timestamp: datetime
    swept_price: float
    swing_index: int
    
    # Metadata for Volume Trap Filter (Populated after filtering)
    volume: float = 0.0
    volume_ma: float = 0.0
    volume_deviation: float = 0.0
