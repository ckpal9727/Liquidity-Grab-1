from typing import List, Optional, Literal
from models.candle import Candle
from models.swing import SwingPoint
from models.impulse import ValidatedImpulse
from models.structure_confirmed import StructureConfirmedEvent

class StructureValidator:
    """
    Detects internal market structure shifts (BOS/MSS) after a sweep and impulse.
    Ensures momentum has flipped by breaking internal resistance/support.
    """
    
    def __init__(self):
        self.confirmed_events: List[StructureConfirmedEvent] = []

    def validate(self, candles: List[Candle], validated_impulses: List[ValidatedImpulse], all_swings: List[SwingPoint]) -> List[StructureConfirmedEvent]:
        """
        Processes validated impulses to find the next structural break.
        
        Args:
            candles: Full list of candles.
            validated_impulses: Sweeps that already pass the Impulse (FVG) validation.
            all_swings: Chronological list of confirmed internal swing points.
        """
        confirmed = []
        
        for imp in validated_impulses:
            sweep_idx = imp.sweep_candle_index
            
            # 1. Identify the 'Minor Resistance/Support Level'
            # For LONG (bearish sweep), look for the first Swing HIGH after sweep_idx.
            # For SHORT (bullish sweep), look for the first Swing LOW after sweep_idx.
            
            target_swing_type = "HIGH" if imp.sweep_direction == "LONG" else "LOW"
            internal_level: Optional[SwingPoint] = None
            
            for s in all_swings:
                if s.index > sweep_idx and s.type == target_swing_type:
                    internal_level = s
                    break
            
            if not internal_level:
                continue
            
            # 2. Look for a CLOSE beyond this level formed AFTER its confirmation candle.
            # A swing at s.index is confirmed at s.index + 3 (assuming n=3).
            # For robustness, we check candles from s.index + 1 onwards, but 
            # practically a break usually happens after confirmation.
            
            # The context says: "Confirm structure shift when: candle.close > that minor lower high"
            # It doesn't explicitly mandate waiting for 'confirmation' candles of the swing level, 
            # but Step 3 swings ARE confirmed swings.
            
            level_price = internal_level.price
            
            # Check candles from level_index + 1 to the end
            for i in range(internal_level.index + 1, len(candles)):
                candle = candles[i]
                
                is_break = False
                if imp.sweep_direction == "LONG":
                    if candle.close > level_price:
                        is_break = True
                else:
                    if candle.close < level_price:
                        is_break = True
                
                if is_break:
                    confirmed.append(StructureConfirmedEvent(
                        sweep_direction=imp.sweep_direction,
                        sweep_candle_index=sweep_idx,
                        structure_type="BOS", # Simplified as BOS/MSS
                        broken_level_price=level_price,
                        broken_level_index=internal_level.index,
                        confirmation_candle_index=i,
                        confirmation_timestamp=candle.timestamp
                    ))
                    # Requirement: Find the FIRST break.
                    break
                    
        return confirmed
