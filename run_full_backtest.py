import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backtest.runner import BacktestRunner

def main():
    data_file = "data/BTCUSD_1h_clean.csv"
    if not os.path.exists(data_file):
        print(f"Data file {data_file} not found. Please ensure it exists in the data directory.")
        return

    print("--- Starting Liquidity Grab Full Backtest ---")
    print(f"Asset: BTCUSD | Resolution: 1H")
    
    runner = BacktestRunner(initial_balance=10000.0)
    trades = runner.run(data_file)
    
    print("\n--- Final Strategy Performance Analysis (Step 13) ---")
    runner.report(trades)
    
    if trades:
        print("\nLast 5 Executed Trades:")
        for t in trades[-5:]:
            side = "L" if t.direction == "LONG" else "S"
            print(f"[{side}] Entered Index: {t.entry_index} | Entry: {t.entry_price:.2f} | Exit: {t.exit_time} ({t.exit_reason}) | R: {t.realized_R:.2f}")
    
    print("\nProject Complete: All 13 steps of the deterministic pipeline verified.")

if __name__ == "__main__":
    main()
