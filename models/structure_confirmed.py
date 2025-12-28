from dataclasses import dataclass
from datetime import datetime
from typing import Literal

@dataclass(frozen=True)
class StructureConfirmedEvent:
    """
    Immutable representation of a trade setup confirmed by a market structure shift.
    Sequence: Sweep -> Impulse (FVG) -> Structure Level Formation -> Break of Structure.
    """
    sweep_direction: Literal["LONG", "SHORT"]
    sweep_candle_index: int
    structure_type: Literal["BOS", "MSS"]
    broken_level_price: float
    broken_level_index: int
    confirmation_candle_index: int
    confirmation_timestamp: datetime
