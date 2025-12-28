import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data.loader import DataLoader
from indicators.detector import SwingDetector
from signals.sweep_detector import SweepDetector

def verify_sweeps():
    data_file = "data/BTCUSD_1h.csv"
    if not os.path.exists(data_file):
        print(f"Data file {data_file} not found. Please run data_load.py first.")
        return

    print(f"Loading data from {data_file}...")
    candles = DataLoader.load_candles(data_file)
    print(f"Loaded {len(candles)} candles.")

    # 1. Detect Swings (Step 3)
    swing_detector = SwingDetector(lookback=3)
    swing_detector.update(candles)
    swings = swing_detector.get_swings()
    print(f"Detected {len(swings)} confirmed swing points.")

    # 2. Detect Sweeps (Step 4)
    sweep_detector = SweepDetector()
    sweep_detector.update(candles, swings)
    sweeps = sweep_detector.get_sweeps()

    print(f"\nDetected {len(sweeps)} raw liquidity sweep events.")
    
    if sweeps:
        print("\nLast 5 Sweep Events:")
        for s in sweeps[-5:]:
            print(f"- Index {s.candle_index:5} | {s.timestamp} | Direction: {s.sweep_direction:5} | Swept Price: {s.swept_price:.2f} (Swing at {s.swing_index})")

        # Select a sample sweep for deeper verification
        sample = sweeps[-1]
        c = candles[sample.candle_index]
        s_price = sample.swept_price
        
        print(f"\nVerifying Sample Sweep at index {sample.candle_index}:")
        print(f"  Candle High: {c.high:.2f}, Low: {c.low:.2f}, Close: {c.close:.2f}")
        print(f"  Swept Price: {s_price:.2f}")
        
        is_valid = False
        if sample.sweep_direction == "LONG":
            # Long Sweep: Low < Swept and Close > Swept
            if c.low < s_price and c.close > s_price:
                is_valid = True
        else:
            # Short Sweep: High > Swept and Close < Swept
            if c.high > s_price and c.close < s_price:
                is_valid = True
                
        if is_valid:
            print(f"✅ Logic check PASSED for {sample.sweep_direction} sweep.")
        else:
            print(f"❌ Logic check FAILED for {sample.sweep_direction} sweep.")

        # Check for Look-ahead / Confirmation Rule
        # Sample sweep index sample.candle_index must be > sample.swing_index + 3
        if sample.candle_index > sample.swing_index + 3:
            print(f"✅ Confirmation rule PASSED: {sample.candle_index} > {sample.swing_index} + 3.")
        else:
            print(f"❌ Confirmation rule FAILED: {sample.candle_index} not after confirmation of swing {sample.swing_index}.")

if __name__ == "__main__":
    verify_sweeps()
