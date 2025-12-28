from typing import Optional
import uuid
from models.signal import Signal, SignalDirection
from models.trade import Trade

class RiskManager:
    """
    Manages risk sizing and stop-loss/take-profit placements.
    """
    
    def __init__(self, risk_per_trade: float = 0.01, tp_rump_ratios: list = None):
        """
        Args:
            risk_per_trade: Fraction of equity to risk per trade (e.g. 0.01 = 1%).
            tp_rump_ratios: List of (Multiplier of Risk, Portion of Position).
                          Default: 3R takes 50%.
        """
        self.risk_per_trade = risk_per_trade
        # Default strategy: TP1 at 3R (50% qty), Leave 50% as runner (TP=inf usually or trailed)
        # We'll represent runner as 'no explicit TP' or very far.
        self.tp_config = tp_rump_ratios if tp_rump_ratios else [(3.0, 0.5)]

    def create_trade_from_signal(self, signal: Signal, equity: float) -> Optional[Trade]:
        if signal.invalidation_level <= 0 or signal.entry_price <= 0:
            return None
            
        risk_amount = equity * self.risk_per_trade
        
        # Calculate distance to stop
        stop_dist = abs(signal.entry_price - signal.invalidation_level)
        if stop_dist == 0:
            return None
            
        # Quantity = Risk / (Entry - Stop)
        # Assuming linear instrument (crypto/stock).
        quantity = risk_amount / stop_dist
        
        # Generate TPs
        tps = []
        is_long = (signal.direction == SignalDirection.LONG)
        
        for r_mult, portion in self.tp_config:
            if is_long:
                target_price = signal.entry_price + (stop_dist * r_mult)
            else:
                target_price = signal.entry_price - (stop_dist * r_mult)
            
            tps.append((target_price, portion))
            
        return Trade(
            trade_id=str(uuid.uuid4())[:8],
            direction=signal.direction,
            entry_time=signal.timestamp,
            entry_price=signal.entry_price,
            quantity=quantity,
            remaining_qty=quantity,
            stop_loss=signal.invalidation_level,
            tp_targets=tps,
            pnl=0.0
        )
