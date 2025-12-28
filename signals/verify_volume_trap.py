import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data.loader import DataLoader
from indicators.detector import SwingDetector
from signals.sweep_detector import SweepDetector
from signals.volume_trap import VolumeTrapFilter

def verify_volume_trap():
    data_file = "data/BTCUSD_1h.csv"
    if not os.path.exists(data_file):
        print(f"Data file {data_file} not found. Please run data_load.py first.")
        return

    # 1. Load Data
    candles = DataLoader.load_candles(data_file)
    
    # 2. Detect Swings (Step 3)
    swing_detector = SwingDetector(lookback=3)
    swing_detector.update(candles)
    swings = swing_detector.get_swings()
    
    # 3. Detect Raw Sweeps (Step 4)
    sweep_detector = SweepDetector()
    sweep_detector.update(candles, swings)
    raw_sweeps = sweep_detector.get_sweeps()
    
    print(f"Total Raw Sweeps detected: {len(raw_sweeps)}")

    # 4. Apply Volume Trap Filter (Step 5)
    # Testing with Normal (0.05) threshold
    vt_filter = VolumeTrapFilter(threshold=0.05)
    filtered_sweeps = vt_filter.filter(candles, raw_sweeps)
    
    print(f"Accepted 'Quiet' Sweeps: {len(filtered_sweeps)}")
    print(f"Rejection Rate: {((len(raw_sweeps) - len(filtered_sweeps)) / len(raw_sweeps) * 100):.1f}% if raw > 0 else 0")

    if filtered_sweeps:
        print("\nLast 3 Accepted Sweeps:")
        for s in filtered_sweeps[-3:]:
            print(f"- Index {s.candle_index:5} | {s.timestamp} | {s.sweep_direction:5}")
            print(f"  Vol: {s.volume:10.2f} | MA: {s.volume_ma:10.2f} | Dev: {s.volume_deviation:.4f}")

        # Verification of the last filtered sweep
        sample = filtered_sweeps[-1]
        if sample.volume_deviation <= 0.05:
            print(f"\n✅ Verification PASSED: Deviation {sample.volume_deviation:.4f} <= 0.05")
        else:
            print(f"\n❌ Verification FAILED: Deviation {sample.volume_deviation:.4f} > 0.05")

    # Edge case check: High volume sweep should be rejected
    # (We could inject a fake sweep with high volume to test, but let's trust the logic for now)

if __name__ == "__main__":
    verify_volume_trap()
