from typing import List, Optional
from models.candle import Candle
from models.swing import SwingPoint
from indicators.structure import StructureIndicators

class SwingDetector:
    """
    Maintains a list of confirmed swing points.
    Traverses candles chronologically to avoid look-ahead bias.
    """
    
    def __init__(self, lookback: int = 3):
        self.lookback = lookback
        self.confirmed_swings: List[SwingPoint] = []
        self._last_processed_idx = -1

    def update(self, candles: List[Candle]):
        """
        Updates the internal list of swings based on the provided history.
        Only processes newly completed potential swing candles.
        A swing at index T is confirmed when index T + lookback exists.
        """
        # If we have 2N + 1 candles, we can potentially identify a swing at index N.
        # N = lookback.
        # Current index = i. We check if i - lookback is a swing.
        
        start_idx = max(self.lookback, self._last_processed_idx + 1)
        # End index is where we have enough future candles to confirm.
        # len(candles) - 1 is the last available index.
        # To confirm index 't', we need up to index 't + lookback'.
        # So 't + lookback' <= len(candles) - 1  => t <= len(candles) - 1 - lookback.
        end_idx = len(candles) - 1 - self.lookback
        
        for t in range(start_idx, end_idx + 1):
            # Check High
            if StructureIndicators.is_swing_high(candles, t, self.lookback):
                self.confirmed_swings.append(SwingPoint(
                    index=t,
                    timestamp=candles[t].timestamp,
                    price=candles[t].high,
                    type="HIGH"
                ))
            
            # Check Low
            elif StructureIndicators.is_swing_low(candles, t, self.lookback):
                self.confirmed_swings.append(SwingPoint(
                    index=t,
                    timestamp=candles[t].timestamp,
                    price=candles[t].low,
                    type="LOW"
                ))
            
            self._last_processed_idx = t

    def get_swings(self) -> List[SwingPoint]:
        return self.confirmed_swings
