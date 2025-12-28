import sys
import os
import pandas as pd

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backtest.runner import BacktestRunner
from analysis.metrics import StrategyMetrics

def run_sensitivity():
    data_file = "data/BTCUSD_1h_clean.csv"
    if not os.path.exists(data_file):
        print("Data file not found.")
        return

    thresholds = [0.03, 0.05, 0.08]
    results = []

    print(f"--- RUNNING VOLUME THRESHOLD SENSITIVITY TEST ---")
    
    for t in thresholds:
        print(f"Testing threshold: {t}...")
        runner = BacktestRunner(volume_threshold=t)
        trades = runner.run(data_file)
        
        metrics = StrategyMetrics.calculate_trade_metrics(trades)
        dd = StrategyMetrics.calculate_drawdown(trades)
        
        results.append({
            "threshold": t,
            "trades": metrics.get("total_trades", 0),
            "win_rate": metrics.get("win_rate", 0),
            "expectancy": metrics.get("expectancy", 0),
            "max_dd": dd.get("max_drawdown_r", 0)
        })

    # Display Comparison Table
    df = pd.DataFrame(results)
    print("\n--- SENSITIVITY RESULTS ---")
    print(df.to_string(index=False, formatters={
        'win_rate': '{:,.2%}'.format,
        'expectancy': '{:,.2f} R'.format,
        'max_dd': '{:,.2f} R'.format
    }))
    
    # Calculate Deltas (relative to baseline 0.05)
    baseline = df[df['threshold'] == 0.05].iloc[0]
    print("\n--- DELTAS (vs 0.05 Baseline) ---")
    for row in results:
        if row['threshold'] == 0.05: continue
        diff_wr = (row['win_rate'] - baseline['win_rate']) * 100
        diff_exp = row['expectancy'] - baseline['expectancy']
        print(f"T={row['threshold']}: WR Δ: {diff_wr:+.1f}% | Exp Δ: {diff_exp:+.2f} R")

if __name__ == "__main__":
    run_sensitivity()
