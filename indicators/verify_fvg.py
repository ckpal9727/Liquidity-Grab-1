import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data.loader import DataLoader
from indicators.fvg_detector import FVGDetector

def verify_fvg():
    data_file = "data/BTCUSD_1h.csv"
    if not os.path.exists(data_file):
        print(f"Data file {data_file} not found. Please run data_load.py first.")
        return

    print(f"Loading data from {data_file}...")
    candles = DataLoader.load_candles(data_file)
    print(f"Loaded {len(candles)} candles.")

    detector = FVGDetector()
    detector.update(candles)
    fvgs = detector.get_fvgs()

    print(f"\nDetected {len(fvgs)} Fair Value Gaps.")
    
    if fvgs:
        print("\nLast 5 FVGs:")
        for f in fvgs[-5:]:
            print(f"- Index {f.candle_index:5} | {f.timestamp} | {f.fvg_type:8} | Range: [{f.lower_boundary:.2f}, {f.upper_boundary:.2f}]")

        # Verification of a sample FVG
        sample = fvgs[-1]
        idx = sample.candle_index
        c_prev2 = candles[idx-2]
        c_curr = candles[idx]
        
        print(f"\nVerifying Sample FVG at index {idx}:")
        if sample.fvg_type == "BULLISH":
            # Bullish: High[idx-2] < Low[idx]
            passed = c_prev2.high < c_curr.low
            print(f"  Bullish Check: {c_prev2.high:.2f} (High i-2) < {c_curr.low:.2f} (Low i)")
            print(f"  Boundaries: Lower={sample.lower_boundary:.2f}, Upper={sample.upper_boundary:.2f}")
        else:
            # Bearish: Low[idx-2] > High[idx]
            passed = c_prev2.low > c_curr.high
            print(f"  Bearish Check: {c_prev2.low:.2f} (Low i-2) > {c_curr.high:.2f} (High i)")
            print(f"  Boundaries: Lower={sample.lower_boundary:.2f}, Upper={sample.upper_boundary:.2f}")

        if passed:
            print("✅ Logic check PASSED.")
        else:
            print("❌ Logic check FAILED.")

if __name__ == "__main__":
    verify_fvg()
