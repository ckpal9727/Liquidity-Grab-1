from typing import List, Optional
from datetime import datetime
from models.entry_signal import EntrySignal
from models.stop_loss import StopLossDefinition
from models.trade_plan import TradeManagementPlan
from models.swing import SwingPoint

class ExitManager:
    """
    Calculates take profit targets and enforces risk management constraints.
    """
    
    def __init__(self, risk_per_trade: float = 0.01, min_rr: float = 2.0, tp1_size: float = 0.5):
        """
        Args:
            risk_per_trade: Risk per trade (0.01 = 1%).
            min_rr: Minimum Risk-Reward ratio (Entry -> TP2).
            tp1_size: Portion of position to close at TP1.
        """
        self.risk_per_trade = risk_per_trade
        self.min_rr = min_rr
        self.tp1_size = tp1_size

    def generate_trade_plans(self, entry_signals: List[EntrySignal], 
                             stop_defs: List[StopLossDefinition], 
                             all_swings: List[SwingPoint]) -> List[TradeManagementPlan]:
        """
        Creates a trade plan for each signal, filtering those that don't meet RR requirements.
        """
        plans = []
        
        # Match entry signals with their stop definitions
        # We can assume they are 1-to-1 and in order if called correctly
        for sig, stop in zip(entry_signals, stop_defs):
            # 1. TP1 — Opposite boundary of entry FVG
            # For LONG (bearing sweep, bullish FVG), entry is at fvg_lower, TP1 is at fvg_upper
            # For SHORT, entry is at fvg_upper, TP1 is at fvg_lower
            if sig.direction == "LONG":
                tp1_price = sig.fvg_upper
            else:
                tp1_price = sig.fvg_lower
                
            # 2. TP2 — Prior significant swing level
            # We need the most recent swing BEFORE the sweep setup started
            # Since confirmed_setups already filtered for 'setup_reference_id'
            # we look for the last HL/HH or LL/LH before the sweep candle index
            
            tp2_price = 0.0
            sweep_idx = stop.calculation_timestamp # Wait, StopLossDefinition has calculation_timestamp but not candle_idx
            # Using sig.setup_reference_id as the anchor (this is the confirmation index)
            # But the sweep happened earlier. sig.signal_timestamp is when BOS/MSS happened.
            
            # Let's find the prior swing level of the SAME direction as the sweep
            # If LONG (bearish sweep), target the prior Swing HIGH.
            # If SHORT (bullish sweep), target the prior Swing LOW.
            
            target_type = "HIGH" if sig.direction == "LONG" else "LOW"
            
            # Find the most recent swing of target_type BEFORE the sweep candle index
            # Wait, EntrySignal doesn't have sweep_candle_index directly, but it's used in detection.
            # Let's assume for simplicity we look for the nearest significant level back from confirmation.
            
            prior_swing: Optional[SwingPoint] = None
            # Scan backwards from setup_reference_id
            for s in reversed(all_swings):
                if s.index < sig.setup_reference_id and s.type == target_type:
                    # Additional check: This swing must be 'significant' (e.g. not the one just swept)
                    # The swing just swept is usually the closest one. We want the one BEFORE that.
                    # Actually, the requirement says "Prior significant swing level". 
                    # If we just swept a LOW, the TP2 is the prior HIGH.
                    prior_swing = s
                    break
            
            if not prior_swing:
                continue
                
            tp2_price = prior_swing.price
            
            # 3. RR Calculation
            # RR = (TP2 - Entry) / (Entry - Stop)
            risk = abs(sig.entry_price - stop.stop_price)
            reward = abs(tp2_price - sig.entry_price)
            
            if risk == 0: continue
            curr_rr = reward / risk
            
            if curr_rr < self.min_rr:
                # INVALID SETUP
                continue
                
            plans.append(TradeManagementPlan(
                direction=sig.direction,
                entry_price=sig.entry_price,
                stop_price=stop.stop_price,
                tp1_price=tp1_price,
                tp1_size_pct=self.tp1_size,
                tp2_price=tp2_price,
                runner_enabled=False, # Default to false for now
                runner_method=None,
                expected_rr=curr_rr,
                risk_pct=self.risk_per_trade,
                calculation_timestamp=datetime.now()
            ))
            
        return plans
