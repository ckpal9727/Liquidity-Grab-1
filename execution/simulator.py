from typing import List, Optional, Literal
from models.candle import Candle
from models.trade_plan import TradeManagementPlan
from models.trade import Trade

class ExecutionSimulator:
    """
    Simulates limit order fills and manages active trades.
    """
    
    def __init__(self):
        self.pending_limit: Optional[TradeManagementPlan] = None
        self.pending_limit_age: int = 0
        self.active_trade: Optional[Trade] = None
        self.closed_trades: List[Trade] = []

    def process_candle(self, candle: Candle, candle_index: int):
        """
        Processes a single candle to fill orders or update exits with priority rules.
        Priority: 1) Stop Loss, 2) Take Profit (Partial/Main), 3) Runner.
        """
        # 1. Handle Pending Limit Order
        if self.pending_limit and not self.active_trade:
            limit = self.pending_limit
            filled = False
            
            if limit.direction == "LONG":
                if candle.low <= limit.entry_price:
                    filled = True
            else:
                if candle.high >= limit.entry_price:
                    filled = True
            
            if filled:
                self.active_trade = Trade(
                    trade_id=len(self.closed_trades) + 1,
                    direction=limit.direction,
                    status="OPEN",
                    entry_index=candle_index,
                    entry_price=limit.entry_price,
                    quantity=1.0, # Sized in runner
                    stop_loss=limit.stop_price,
                    tp1_price=limit.tp1_price,
                    tp2_price=limit.tp2_price
                )
                self.pending_limit = None
                self.pending_limit_age = 0
            else:
                # Expire after 10 bars
                self.pending_limit_age += 1
                if self.pending_limit_age > 10:
                    self.pending_limit = None
                    self.pending_limit_age = 0

        # 2. Manage Open Trade
        if self.active_trade:
            t = self.active_trade
            
            # --- PRIORITY 1: STOP LOSS ---
            sl_hit = False
            if t.direction == "LONG":
                if candle.low <= t.stop_loss:
                    sl_hit = True
            else:
                if candle.high >= t.stop_loss:
                    sl_hit = True
                    
            if sl_hit:
                self._close_trade(t, candle, candle_index, "SL", t.stop_loss)
                return

            # --- PRIORITY 2: TAKE PROFIT (Partial TP1) ---
            if not t.tp1_filled:
                tp1_hit = False
                if t.direction == "LONG":
                    if candle.high >= t.tp1_price:
                        tp1_hit = True
                else:
                    if candle.low <= t.tp1_price:
                        tp1_hit = True
                
                if tp1_hit:
                    t.tp1_filled = True
                    t.status = "PARTIAL"
                    # In this modular engine, we track the hit. 
                    # Runner uses this to calculate realized_R later.

            # --- PRIORITY 3: TAKE PROFIT (Main TP2) ---
            if not t.tp2_filled:
                tp2_hit = False
                if t.direction == "LONG":
                    if candle.high >= t.tp2_price:
                        tp2_hit = True
                else:
                    if candle.low <= t.tp2_price:
                        tp2_hit = True
                    
                if tp2_hit:
                    t.tp2_filled = True
                    # If runner is NOT enabled, TP2 closes the trade.
                    # Per context Step 11, TP2 closes "remaining fixed portion".
                    # For simplicity, if no runner, TP2 closes trade.
                    self._close_trade(t, candle, candle_index, "TP2", t.tp2_price)
                    return

    def _close_trade(self, trade: Trade, candle: Candle, index: int, reason: str, price: float):
        """Finalizes a trade and calculates realized performance."""
        trade.status = "CLOSED"
        trade.exit_index = index
        trade.exit_time = candle.timestamp
        trade.exit_price = price
        trade.exit_reason = reason
        
        # Calculate Realized R
        risk = abs(trade.entry_price - trade.stop_loss)
        if risk > 0:
            raw_pnl = (trade.exit_price - trade.entry_price) if trade.direction == "LONG" else (trade.entry_price - trade.exit_price)
            trade.realized_R = raw_pnl / risk
            
        self.closed_trades.append(trade)
        self.active_trade = None
