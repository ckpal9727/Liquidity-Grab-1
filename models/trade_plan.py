from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Optional

@dataclass(frozen=True)
class TradeManagementPlan:
    """
    Immutable representation of a trade's exit and management strategy.
    Calculated at entry signal time.
    """
    direction: Literal["LONG", "SHORT"]
    entry_price: float
    stop_price: float
    tp1_price: float
    tp1_size_pct: float # e.g., 0.5 for 50%
    tp2_price: float
    runner_enabled: bool
    runner_method: Optional[Literal["STRUCTURE", "EMA"]]
    expected_rr: float # Using TP2 as the main target for RR calculation
    risk_pct: float # Risk per trade (e.g., 0.01 for 1%)
    calculation_timestamp: datetime
