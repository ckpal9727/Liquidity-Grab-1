import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data.loader import DataLoader
from indicators.detector import SwingDetector
from signals.sweep_detector import SweepDetector
from signals.volume_trap import VolumeTrapFilter
from indicators.fvg_detector import FVGDetector
from signals.impulse_validator import ImpulseValidator

def verify_impulse():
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
    
    # 4. Filter Quiet Sweeps (Step 5)
    vt_filter = VolumeTrapFilter(threshold=0.05)
    quiet_sweeps = vt_filter.filter(candles, raw_sweeps)
    
    # 5. Detect FVGs (Step 6)
    fvg_detector = FVGDetector()
    fvg_detector.update(candles)
    all_fvgs = fvg_detector.get_fvgs()
    
    print(f"Total Quiet Sweeps: {len(quiet_sweeps)}")
    print(f"Total FVGs detected: {len(all_fvgs)}")

    # 6. Validate Impulses (Step 7)
    validator = ImpulseValidator()
    validated_events = validator.validate(quiet_sweeps, all_fvgs)
    
    print(f"\nValidated Impulse Events: {len(validated_events)}")
    print(f"Mass Filtering Rate: {((len(quiet_sweeps) - len(validated_events)) / len(quiet_sweeps) * 100):.1f}% if quiet > 0 else 0")

    if validated_events:
        print("\nLast 3 Validated Events:")
        for e in validated_events[-3:]:
            print(f"- Sweep {e.sweep_direction} at index {e.sweep_candle_index}")
            print(f"  Impulse FVG ({e.impulse_fvg_type}) at index {e.impulse_fvg_index}")
            print(f"  Confirmed at: {e.confirmation_timestamp}")

        # Verification of logic
        sample = validated_events[-1]
        
        # Rule 1: FVG must be AFTER sweep
        if sample.impulse_fvg_index > sample.sweep_candle_index:
            print(f"\n✅ Chronology PASSED: Impulse {sample.impulse_fvg_index} > Sweep {sample.sweep_candle_index}")
        else:
            print(f"\n❌ Chronology FAILED")
            
        # Rule 2: Opposite direction
        if (sample.sweep_direction == "LONG" and sample.impulse_fvg_type == "BULLISH") or \
           (sample.sweep_direction == "SHORT" and sample.impulse_fvg_type == "BEARISH"):
            print(f"✅ Direction PASSED: Sweep {sample.sweep_direction} confirmed by {sample.impulse_fvg_type} impulse.")
        else:
            print(f"❌ Direction FAILED")

if __name__ == "__main__":
    verify_impulse()
