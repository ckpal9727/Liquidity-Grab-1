from typing import List, Optional
from models.candle import Candle
from models.sweep import LiquiditySweep
from indicators.common import CommonIndicators

class VolumeTrapFilter:
    """
    Filters raw liquidity sweeps using volume deviation from SMA.
    Rejects sweeps on high-volume spikes.
    """
    
    def __init__(self, threshold: float = 0.05, ma_period: int = 20):
        """
        Args:
            threshold: Maximum allowed deviation from Volume MA (default 0.05 = 5%).
            ma_period: Period for the Volume Simple Moving Average.
        """
        self.threshold = threshold
        self.ma_period = ma_period
        self.filtered_sweeps: List[LiquiditySweep] = []

    def filter(self, candles: List[Candle], raw_sweeps: List[LiquiditySweep]) -> List[LiquiditySweep]:
        """
        Filters a list of raw sweeps against the Volume Trap logic.
        
        Args:
            candles: Full list of candles for Volume MA calculation.
            raw_sweeps: List of raw LiquiditySweep events.
            
        Returns:
            List of accepted (filtered) LiquiditySweep events with metadata.
        """
        accepted = []
        
        for sweep in raw_sweeps:
            idx = sweep.candle_index
            
            # 1. Ensure enough history for Volume MA
            # We need ma_period candles ending at 'idx'
            if idx < self.ma_period - 1:
                # "If Volume_MA is unavailable -> skip filtering for that candle"
                # This is ambiguous. In the context of a "conservative filter",
                # if we can't prove it's quiet, we shouldn't accept it.
                # However, "skip filtering" could mean "let it through".
                # Given "Most sweeps should be rejected", I will NOT accept it.
                continue
            
            # Calculate Volume MA ending at the sweep candle (inclusive)
            history = candles[:idx + 1]
            vma = CommonIndicators.calculate_volume_ma(history, self.ma_period)
            
            if vma <= 0:
                continue
            
            candle_volume = candles[idx].volume
            
            # volume_deviation = abs(candle.volume - Volume_MA) / Volume_MA
            deviation = abs(candle_volume - vma) / vma
            
            # Acceptance logic
            if deviation <= self.threshold:
                # Add metadata to the sweep (creating a new instance since they are frozen)
                filtered_sweep = LiquiditySweep(
                    sweep_direction=sweep.sweep_direction,
                    candle_index=sweep.candle_index,
                    timestamp=sweep.timestamp,
                    swept_price=sweep.swept_price,
                    swing_index=sweep.swing_index,
                    volume=candle_volume,
                    volume_ma=vma,
                    volume_deviation=deviation
                )
                accepted.append(filtered_sweep)
                
        return accepted
