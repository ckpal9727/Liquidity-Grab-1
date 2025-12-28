from typing import List, Optional
from models.candle import Candle
from models.fvg import FairValueGap

class PatternIndicators:
    """
    Pattern recognition: Fair Value Gap (FVG) detection.
    """
    
    @staticmethod
    def detect_fvg(candles: List[Candle], index: int) -> Optional[FairValueGap]:
        """
        Check if an FVG was formed by the 3-candle sequence ending at 'index'.
        Sequence: Candle 1 (index-2), Candle 2 (index-1), Candle 3 (index).
        """
        if index < 2:
            return None
            
        c1 = candles[index - 2]
        # c2 = candles[index - 1] # Ignored per logic definition
        c3 = candles[index]
        
        # Bullish FVG: Candle 1 high < Candle 3 low
        if c1.high < c3.low:
            return FairValueGap(
                fvg_type="BULLISH",
                lower_boundary=c1.high,
                upper_boundary=c3.low,
                candle_index=index,
                timestamp=c3.timestamp
            )
            
        # Bearish FVG: Candle 1 low > Candle 3 high
        if c1.low > c3.high:
            return FairValueGap(
                fvg_type="BEARISH",
                lower_boundary=c3.high,
                upper_boundary=c1.low,
                candle_index=index,
                timestamp=c3.timestamp
            )
            
        return None
