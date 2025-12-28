import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data.loader import DataLoader
from indicators.detector import SwingDetector

def verify_swings():
    data_file = "data/BTCUSD_1h.csv"
    if not os.path.exists(data_file):
        print(f"Data file {data_file} not found. Please run data_load.py first.")
        return

    print(f"Loading data from {data_file}...")
    candles = DataLoader.load_candles(data_file)
    print(f"Loaded {len(candles)} candles.")

    detector = SwingDetector(lookback=3)
    detector.update(candles)
    swings = detector.get_swings()

    print(f"\nDetected {len(swings)} swing points.")
    
    if swings:
        print("\nLast 5 Swing Points:")
        for s in swings[-5:]:
            print(f"- Index {s.index:5} | {s.timestamp} | {s.type:4} | Price: {s.price:.2f}")

        # Verification of a random swing point
        pivot = swings[-1]
        t = pivot.index
        lookback = 3
        
        is_valid = True
        if pivot.type == "HIGH":
            for i in range(1, lookback + 1):
                if candles[t-i].high >= candles[t].high or candles[t+i].high >= candles[t].high:
                    is_valid = False
                    break
        else:
            for i in range(1, lookback + 1):
                if candles[t-i].low <= candles[t].low or candles[t+i].low <= candles[t].low:
                    is_valid = False
                    break
        
        if is_valid:
            print(f"\n✅ Verification of last swing point (Index {t}) passed strict symmetric rules.")
        else:
            print(f"\n❌ Verification of last swing point (Index {t}) FAILED strict symmetric rules.")

if __name__ == "__main__":
    verify_swings()
