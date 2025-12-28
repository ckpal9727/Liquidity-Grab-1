from typing import List, Literal, Optional
from models.candle import Candle
from models.sweep import LiquiditySweep
from models.fvg import FairValueGap
from models.impulse import ValidatedImpulse

class ImpulseValidator:
    """
    Validates that a liquidity sweep is followed by an impulsive reversal
    evidenced by the creation of an opposite-direction FVG.
    """
    
    def __init__(self):
        self.validated_events: List[ValidatedImpulse] = []
        self._last_sweep_processed_idx = -1

    def validate(self, raw_sweeps: List[LiquiditySweep], all_fvgs: List[FairValueGap]) -> List[ValidatedImpulse]:
        """
        Correlates sweeps with subsequent FVGs.
        
        Args:
            raw_sweeps: List of qualified (quiet) liquidity sweeps.
            all_fvgs: Chronological list of all detected FVGs.
            
        Returns:
            List of validated sweep+impulse events.
        """
        validated = []
        
        for sweep in raw_sweeps:
            # We only care about FVGs that form AFTER the sweep candle
            sweep_idx = sweep.candle_index
            
            # Find the first FVG that forms after this sweep in the REVERSAL direction
            target_fvg_type = "BULLISH" if sweep.sweep_direction == "LONG" else "BEARISH"
            
            # Since all_fvgs is chronological, we look for the next qualifying one
            for fvg in all_fvgs:
                if fvg.candle_index > sweep_idx:
                    if fvg.fvg_type == target_fvg_type:
                        # Found validation!
                        validated.append(ValidatedImpulse(
                            sweep_direction=sweep.sweep_direction,
                            sweep_candle_index=sweep_idx,
                            impulse_fvg_index=fvg.candle_index,
                            impulse_fvg_type=fvg.fvg_type,
                            impulse_fvg_upper=fvg.upper_boundary,
                            impulse_fvg_lower=fvg.lower_boundary,
                            swept_price=sweep.swept_price,
                            confirmation_timestamp=fvg.timestamp
                        ))
                        # Rule: Only the FIRST qualifying FVG after a sweep is needed?
                        # Or does one FVG validate multiple pending sweeps?
                        # Usually, one impulse confirms the immediate prior sweep.
                        break
        
        return validated
