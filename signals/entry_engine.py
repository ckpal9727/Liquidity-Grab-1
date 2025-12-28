from typing import List, Optional
from models.candle import Candle
from models.fvg import FairValueGap
from models.structure_confirmed import StructureConfirmedEvent
from models.entry_signal import EntrySignal
from models.impulse import ValidatedImpulse

class EntryEngine:
    """
    Generates limit entry signals based on FVG retests after full setup confirmation.
    """
    
    def __init__(self, use_50_percent: bool = False):
        """
        Args:
            use_50_percent: If True, uses the midpoint of the FVG as entry price. 
                            If False, uses the boundary (Option A).
        """
        self.use_50_percent = use_50_percent
        self.entry_signals: List[EntrySignal] = []

    def generate_signals(self, confirmed_setups: List[StructureConfirmedEvent], 
                         validated_impulses: List[ValidatedImpulse]) -> List[EntrySignal]:
        """
        Calculates limit levels for each confirmed setup.
        
        Args:
            confirmed_setups: Setups that passed structural confirmation (Step 8).
            validated_impulses: The impulse validation mapping (Step 7) to find the FVG.
        """
        signals = []
        
        for setup in confirmed_setups:
            # 1. Find the validating impulse and its FVG for this setup
            # We match by sweep_candle_index and direction
            matching_impulse: Optional[ValidatedImpulse] = None
            for imp in validated_impulses:
                if (imp.sweep_candle_index == setup.sweep_candle_index and 
                    imp.sweep_direction == setup.sweep_direction):
                    matching_impulse = imp
                    break
            
            if not matching_impulse:
                continue
                
            # 2. Determine Entry Price
            entry_price = 0.0
            fvg_upper = matching_impulse.impulse_fvg_upper
            fvg_lower = matching_impulse.impulse_fvg_lower
            
            if setup.sweep_direction == "LONG":
                # Option A: FVG lower boundary
                # Option B: 50% midpoint
                if self.use_50_percent:
                    entry_price = (fvg_upper + fvg_lower) / 2
                else:
                    entry_price = fvg_lower
            else:
                # SHORT
                if self.use_50_percent:
                    entry_price = (fvg_upper + fvg_lower) / 2
                else:
                    entry_price = fvg_upper
            
            signals.append(EntrySignal(
                direction=setup.sweep_direction,
                entry_price=entry_price,
                swept_level_price=matching_impulse.swept_price, # This comes from the LiquiditySweep metadata
                fvg_upper=fvg_upper,
                fvg_lower=fvg_lower,
                fvg_index=matching_impulse.impulse_fvg_index,
                setup_reference_id=setup.confirmation_candle_index,
                signal_timestamp=setup.confirmation_timestamp
            ))
            
        return signals
