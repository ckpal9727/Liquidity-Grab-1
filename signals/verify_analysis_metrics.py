import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models.trade import Trade
from analysis.metrics import StrategyMetrics

def verify_metrics_logic():
    print("--- Verifying Statistical Metrics Logic ---")
    
    # Synthetic Trades: 2 wins of 2R, 2 losses of -1R
    # Expected Win Rate: 50%
    # Expected Total R: 2R
    # Expected Expectancy: (0.5 * 2) + (0.5 * -1) = 0.5R
    trades = [
        Trade(1, "LONG", "CLOSED", 10, 50000, 1, 49000, 51000, 52000, True, True, False, 20, datetime.now(), 52000, "TP2", 2.0),
        Trade(2, "LONG", "CLOSED", 30, 50500, 1, 49500, 51500, 52500, True, True, False, 40, datetime.now(), 52500, "TP2", 2.0),
        Trade(3, "SHORT", "CLOSED", 50, 51000, 1, 52000, 50000, 49000, False, False, False, 60, datetime.now(), 52000, "SL", -1.0),
        Trade(4, "SHORT", "CLOSED", 70, 50500, 1, 51500, 50500, 49500, False, False, False, 80, datetime.now(), 51500, "SL", -1.0),
    ]
    
    metrics = StrategyMetrics.calculate_trade_metrics(trades)
    
    print(f"Total Trades: {metrics['total_trades']} (Expected 4)")
    print(f"Win Rate: {metrics['win_rate']*100:.1f}% (Expected 50.0%)")
    print(f"Expectancy: {metrics['expectancy']:.2f} R (Expected 0.50)")
    print(f"Total R: {metrics['total_r']:.2f} R (Expected 2.00)")
    
    if abs(metrics['expectancy'] - 0.5) < 0.01:
        print("✅ Expectancy Logic PASSED")
    else:
        print("❌ Expectancy Logic FAILED")

    # Drawdown Check
    dd = StrategyMetrics.calculate_drawdown(trades)
    print(f"Max Consecutive Losses: {dd['max_consecutive_losses']} (Expected 2)")
    
    if dd['max_consecutive_losses'] == 2:
        print("✅ Losing Streak Logic PASSED")
    else:
        print("❌ Losing Streak Logic FAILED")

if __name__ == "__main__":
    verify_metrics_logic()
