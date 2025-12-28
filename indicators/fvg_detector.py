from typing import List
from models.candle import Candle
from models.fvg import FairValueGap
from indicators.pattern import PatternIndicators

class FVGDetector:
    """
    Maintains a chronological list of all valid Fair Value Gap zones.
    Traverses candles to identify imbalances as they occur.
    """
    
    def __init__(self):
        self.all_fvgs: List[FairValueGap] = []
        self._last_processed_idx = -1

    def update(self, candles: List[Candle]):
        """
        Updates the list of FVGs based on new candle data.
        
        Args:
            candles: Full list of candles.
        """
        # FVG detection requires 3 candles (i-2, i-1, i)
        start_idx = max(2, self._last_processed_idx + 1)
        end_idx = len(candles) - 1
        
        for i in range(start_idx, end_idx + 1):
            fvg = PatternIndicators.detect_fvg(candles, i)
            if fvg:
                self.all_fvgs.append(fvg)
            self._last_processed_idx = i

    def get_fvgs(self) -> List[FairValueGap]:
        """Returns the chronological list of all detected FVGs."""
        return self.all_fvgs
