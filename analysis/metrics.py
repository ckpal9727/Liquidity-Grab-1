import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime
from models.trade import Trade

class StrategyMetrics:
    """
    Calculates comprehensive trade and equity performance metrics.
    All calculations are based on R-multiples for consistency.
    """
    
    @staticmethod
    def calculate_trade_metrics(trades: List[Trade]) -> Dict[str, Any]:
        if not trades:
            return {}
            
        r_values = [t.realized_R for t in trades]
        winning_trades = [t for t in trades if t.realized_R > 0]
        losing_trades = [t for t in trades if t.realized_R < 0]
        breakeven_trades = [t for t in trades if t.realized_R == 0]
        
        total = len(trades)
        win_rate = len(winning_trades) / total
        loss_rate = len(losing_trades) / total
        be_rate = len(breakeven_trades) / total
        
        avg_win_r = np.mean([t.realized_R for t in winning_trades]) if winning_trades else 0
        avg_loss_r = np.mean([t.realized_R for t in losing_trades]) if losing_trades else 0
        
        # Expectancy = (WinRate * AvgWinR) - (LossRate * abs(AvgLossR))
        expectancy = (win_rate * avg_win_r) + (loss_rate * avg_loss_r) # avg_loss_r is negative
        
        gross_profit = sum([t.realized_R for t in winning_trades])
        gross_loss = abs(sum([t.realized_R for t in losing_trades]))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
        
        return {
            "total_trades": total,
            "win_rate": win_rate,
            "loss_rate": loss_rate,
            "be_rate": be_rate,
            "avg_r": np.mean(r_values),
            "median_r": np.median(r_values),
            "best_r": max(r_values),
            "worst_r": min(r_values),
            "avg_win_r": avg_win_r,
            "avg_loss_r": avg_loss_r,
            "expectancy": expectancy,
            "profit_factor": profit_factor,
            "total_r": sum(r_values)
        }

    @staticmethod
    def calculate_drawdown(trades: List[Trade]) -> Dict[str, Any]:
        """Calculates drawdown metrics based on cumulative R curve."""
        if not trades:
            return {}
            
        r_values = [t.realized_R for t in trades]
        equity_curve = np.cumsum(r_values)
        running_max = np.maximum.accumulate(equity_curve)
        drawdowns = running_max - equity_curve
        
        max_dd = np.max(drawdowns)
        
        # Losing Streaks
        current_streak = 0
        max_streak = 0
        streaks = []
        
        for r in r_values:
            if r < 0:
                current_streak += 1
            else:
                if current_streak > 0:
                    streaks.append(current_streak)
                max_streak = max(max_streak, current_streak)
                current_streak = 0
        if current_streak > 0: streaks.append(current_streak)
        
        return {
            "max_drawdown_r": max_dd,
            "avg_drawdown_r": np.mean(drawdowns),
            "max_consecutive_losses": max_streak,
            "avg_losing_streak": np.mean(streaks) if streaks else 0
        }

    @staticmethod
    def group_by_session(trades: List[Trade]) -> Dict[str, Dict[str, Any]]:
        """Groups trades by major market sessions (UTC)."""
        sessions = {
            "ASIA": (0, 8),
            "LONDON": (8, 16),
            "NY": (13, 21), # Overlap included
        }
        
        results = {}
        for name, (start, end) in sessions.items():
            session_trades = []
            for t in trades:
                # We need entry_time but Trade model has entry_index. 
                # Assuming entry_time is available via reporting.
                if t.exit_time: # Using exit_time as a proxy if entry_time is missing
                    hour = t.exit_time.hour
                    if start <= hour < end:
                        session_trades.append(t)
            
            if session_trades:
                results[name] = StrategyMetrics.calculate_trade_metrics(session_trades)
                
        return results
