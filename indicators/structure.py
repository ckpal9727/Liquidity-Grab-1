from typing import List, Optional
from models.candle import Candle
from models.swing import SwingPoint

class StructureIndicators:
    """
    Market structure analysis: Swing High and Swing Low detection.
    """
    
    @staticmethod
    def is_swing_high(candles: List[Candle], index: int, lookback: int = 3) -> bool:
        """
        Check if candle at 'index' is a swing high.
        Symmetric logic: Candle[index].high > Candle[index-N...index-1].high 
                        AND Candle[index].high > Candle[index+1...index+N].high
        """
        if index < lookback or index > len(candles) - 1 - lookback:
            return False
        
        target_high = candles[index].high
        
        # Check previous N candles (Strict equality check: must be higher)
        for i in range(1, lookback + 1):
            if candles[index - i].high >= target_high:
                return False
                
        # Check next N candles
        for i in range(1, lookback + 1):
            if candles[index + i].high >= target_high:
                return False
                
        return True

    @staticmethod
    def is_swing_low(candles: List[Candle], index: int, lookback: int = 3) -> bool:
        """
        Check if candle at 'index' is a swing low.
        Symmetric logic: Candle[index].low < Candle[index-N...index-1].low 
                        AND Candle[index].low < Candle[index+1...index+N].low
        """
        if index < lookback or index > len(candles) - 1 - lookback:
            return False
        
        target_low = candles[index].low
        
        # Check previous N candles
        for i in range(1, lookback + 1):
            if candles[index - i].low <= target_low:
                return False
                
        # Check next N candles
        for i in range(1, lookback + 1):
            if candles[index + i].low <= target_low:
                return False
                
        return True
