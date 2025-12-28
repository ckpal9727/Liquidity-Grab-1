from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Optional

@dataclass
class Trade:
    """
    Mutable representation of a trade's execution state.
    Used for tracking and reporting in the backtest runner.
    """
    trade_id: int
    direction: Literal["LONG", "SHORT"]
    status: Literal["PENDING", "OPEN", "PARTIAL", "CLOSED"]
    entry_index: int
    entry_price: float
    quantity: float
    stop_loss: float
    tp1_price: float
    tp2_price: float
    
    # State tracking
    tp1_filled: bool = False
    tp2_filled: bool = False
    runner_active: bool = False
    exit_index: Optional[int] = None
    exit_time: Optional[datetime] = None
    exit_price: Optional[float] = None
    exit_reason: Optional[Literal["SL", "TP1", "TP2", "RUNNER", "FORCE_CLOSE"]] = None
    realized_R: float = 0.0 # Performance relative to initial risk
