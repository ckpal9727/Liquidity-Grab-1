from dataclasses import dataclass
from datetime import datetime
from typing import Literal

@dataclass(frozen=True)
class ValidatedImpulse:
    """
    Immutable representation of a liquidity sweep validated by a reversal impulse (FVG).
    """
    sweep_direction: Literal["LONG", "SHORT"]
    sweep_candle_index: int
    impulse_fvg_index: int
    impulse_fvg_type: Literal["BULLISH", "BEARISH"]
    impulse_fvg_upper: float
    impulse_fvg_lower: float
    swept_price: float
    confirmation_timestamp: datetime
