from dataclasses import dataclass
from datetime import datetime
from typing import Literal

@dataclass(frozen=True)
class StopLossDefinition:
    """
    Immutable representation of a stop loss definition.
    Calculated at entry signal time and remains fixed.
    """
    direction: Literal["LONG", "SHORT"]
    entry_price: float
    stop_price: float
    swept_level_price: float
    fvg_reference_price: float # fvg_lower for LONG, fvg_upper for SHORT
    buffer_type: Literal["FIXED_PCT", "ATR"]
    buffer_value: float
    calculation_timestamp: datetime
