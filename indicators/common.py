from typing import List
from models.candle import Candle

class CommonIndicators:
    """
    Common technical indicators.
    """
    
    @staticmethod
    def calculate_volume_ma(candles: List[Candle], period: int = 20) -> float:
        """
        Calculates the Simple Moving Average of volume for the last 'period' candles.
        Assumes the last candle in the list is the current one.
        """
        if len(candles) < period:
            return 0.0 # Or None, or handle differently
            
        recent_candles = candles[-period:]
        total_volume = sum(c.volume for c in recent_candles)
        return total_volume / period
