from typing import List, Optional, Literal
from datetime import datetime
from models.entry_signal import EntrySignal
from models.stop_loss import StopLossDefinition

class StopPlacementLogic:
    """
    Calculates robust stop loss levels for entry signals.
    Stops are placed beyond both the swept level and the identifying FVG.
    """
    
    def __init__(self, buffer_pct: float = 0.001):
        """
        Args:
            buffer_pct: Fixed percentage buffer (e.g., 0.001 for 0.1%).
        """
        self.buffer_pct = buffer_pct

    def calculate_stops(self, entry_signals: List[EntrySignal]) -> List[StopLossDefinition]:
        """
        Generates stop loss definitions for a list of entry signals.
        """
        stops = []
        
        for sig in entry_signals:
            if sig.direction == "LONG":
                # Protective level = min(swept_low, fvg_lower)
                protective_level = min(sig.swept_level_price, sig.fvg_lower)
                buffer_amount = protective_level * self.buffer_pct
                stop_price = protective_level - buffer_amount
                
                fvg_ref = sig.fvg_lower
            else:
                # Protective level = max(swept_high, fvg_upper)
                protective_level = max(sig.swept_level_price, sig.fvg_upper)
                buffer_amount = protective_level * self.buffer_pct
                stop_price = protective_level + buffer_amount
                
                fvg_ref = sig.fvg_upper
                
            stops.append(StopLossDefinition(
                direction=sig.direction,
                entry_price=sig.entry_price,
                stop_price=stop_price,
                swept_level_price=sig.swept_level_price,
                fvg_reference_price=fvg_ref,
                buffer_type="FIXED_PCT",
                buffer_value=self.buffer_pct,
                calculation_timestamp=datetime.now() # In real backtest, this would be sig.signal_timestamp
            ))
            
        return stops
