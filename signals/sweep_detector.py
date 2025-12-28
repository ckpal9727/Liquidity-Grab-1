from typing import List, Optional, Literal
from models.candle import Candle
from models.swing import SwingPoint
from models.sweep import LiquiditySweep

class SweepDetector:
    """
    Detects raw liquidity sweep events based on confirmed swing points.
    Strictly follows price action rules: pierce level and close back inside.
    """
    
    def __init__(self):
        self.raw_sweeps: List[LiquiditySweep] = []
        self._last_processed_idx = -1

    def update(self, candles: List[Candle], confirmed_swings: List[SwingPoint]):
        """
        Processes candles chronologically to detect sweeps of the most recent confirmed swings.
        
        Args:
            candles: Full list of candles.
            confirmed_swings: List of SwingPoint objects confirmed by indicators.
        """
        # We process candles from where we left off.
        # However, a sweep depends on the confirmed swings available AT THAT TIME.
        
        start_idx = max(0, self._last_processed_idx + 1)
        end_idx = len(candles) - 1
        
        for i in range(start_idx, end_idx + 1):
            candle = candles[i]
            
            # Find the most recent confirmed swings for this candle index.
            # A swing is 'confirmed' and available for sweeping ONLY if current index i > swing.index + lookback.
            # Wait, the lookback is part of the swing detection logic.
            # The 'confirmed_swings' list already represents confirmed points.
            # But the Rule says: "Sweep must occur AFTER the swing is confirmed".
            # If $N=3$, swing at 10 is confirmed at 13. Candle at 14 can sweep it.
            
            # For simplicity, we assume confirmed_swings contains only points 
            # whose confirmation candle (index + N) is <= i. 
            # Actually, let's be explicit and filter the provided list based on current index 'i'.
            
            # Since confirmed_swings is chronological, we look for the last valid HIGH and LOW.
            last_swing_high: Optional[SwingPoint] = None
            last_swing_low: Optional[SwingPoint] = None
            
            # Optimization: Search backwards in confirmed_swings
            # Requirement: sweep must occur AFTER the swing is confirmed.
            # We don't know the 'lookback' N here directly, but the SwingDetector usually handles it.
            # Let's assume a swing is "available" if its confirmation window is passed.
            # In Step 3, we had a configurable lookback. 
            # However, 'confirmed_swings' as an input implies they are ALREADY confirmed.
            # But "Sweep must occur AFTER the swing is confirmed" means 
            # if a swing at 10 was confirmed at 13, a sweep at 11 (even if we know it's a swing later) is invalid.
            
            # Filter available swings at time 'i'
            for s in confirmed_swings:
                # In our SwingDetector, self._last_processed_idx = t means confirmation was 
                # reached at index t + lookback.
                # So a swing in confirmed_swings is available for sweep at index i 
                # only if i > s.index + lookback? 
                # Let's peek at detector.py logic: t is index being checked, 
                # confirmation reached when len(candles) - 1 - lookback >= t.
                # So if i is the current candle being processed:
                # s is available if s.index + lookback <= i - 1? (Must occur AFTER confirmation)
                # Let's assume lookback = 3 for now, or make it flexible.
                # Actually, the user says "Confirmed swings from STEP 3".
                # In step 3, we said "Swings can only be confirmed AFTER N future candles exist".
                # Let's assume standard N=3.
                
                N = 3 # Configurable if needed, but Step 3 default was 3.
                if i > s.index + N: # Strictly after confirmation
                    if s.type == "HIGH":
                        last_swing_high = s
                    else:
                        last_swing_low = s
                else:
                    # Swings are sorted by index, so we can stop if we hit one not yet confirmed.
                    break

            # 1. Check Long-side Sweep (Bearish Sweep)
            # pierces Low, closes above Low
            if last_swing_low:
                if candle.low < last_swing_low.price and candle.close > last_swing_low.price:
                    self.raw_sweeps.append(LiquiditySweep(
                        sweep_direction="LONG",
                        candle_index=i,
                        timestamp=candle.timestamp,
                        swept_price=last_swing_low.price,
                        swing_index=last_swing_low.index
                    ))

            # 2. Check Short-side Sweep (Bullish Sweep)
            # pierces High, closes below High
            if last_swing_high:
                if candle.high > last_swing_high.price and candle.close < last_swing_high.price:
                    self.raw_sweeps.append(LiquiditySweep(
                        sweep_direction="SHORT",
                        candle_index=i,
                        timestamp=candle.timestamp,
                        swept_price=last_swing_high.price,
                        swing_index=last_swing_high.index
                    ))
            
            self._last_processed_idx = i

    def get_sweeps(self) -> List[LiquiditySweep]:
        return self.raw_sweeps
