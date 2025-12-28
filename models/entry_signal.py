from dataclasses import dataclass
from datetime import datetime
from typing import Literal

@dataclass(frozen=True)
class EntrySignal:
    """
    Immutable representation of an entry signal (LIMIT order).
    Generated after a full setup (Sweep, Volume Trap, Impulse, Structure Shift) is confirmed.
    """
    direction: Literal["LONG", "SHORT"]
    entry_price: float
    swept_level_price: float
    fvg_upper: float
    fvg_lower: float
    fvg_index: int
    setup_reference_id: int # The index of the confirmation candle (Step 8)
    signal_timestamp: datetime
