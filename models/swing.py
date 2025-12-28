from dataclasses import dataclass
from datetime import datetime
from typing import Literal

@dataclass(frozen=True)
class SwingPoint:
    """
    Immutable representation of a detected liquidity reference point.
    """
    index: int
    timestamp: datetime
    price: float
    type: Literal["HIGH", "LOW"]
