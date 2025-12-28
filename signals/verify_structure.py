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
from signals.structure_validator import StructureValidator

def verify_structure():
    data_file = "data/BTCUSD_1h.csv"
    if not os.path.exists(data_file):
        print(f"Data file {data_file} not found. Please run data_load.py first.")
        return

    # 1. Load Data
    candles = DataLoader.load_candles(data_file)
    
    # 2. Detect Swings (Step 3)
    swing_detector = SwingDetector(lookback=3)
    swing_detector.update(candles)
    all_swings = swing_detector.get_swings()
    
    # 3. Detect Raw Sweeps (Step 4)
    sweep_detector = SweepDetector()
    sweep_detector.update(candles, all_swings)
    raw_sweeps = sweep_detector.get_sweeps()
    
    # 4. Filter Quiet Sweeps (Step 5)
    vt_filter = VolumeTrapFilter(threshold=0.05)
    quiet_sweeps = vt_filter.filter(candles, raw_sweeps)
    
    # 5. Detect FVGs (Step 6)
    fvg_detector = FVGDetector()
    fvg_detector.update(candles)
    all_fvgs = fvg_detector.get_fvgs()
    
    # 6. Validate Impulses (Step 7)
    imp_validator = ImpulseValidator()
    validated_impulses = imp_validator.validate(quiet_sweeps, all_fvgs)
    
    print(f"Total Validated Impulses: {len(validated_impulses)}")

    # 7. Validate Structure Shift (Step 8)
    struct_validator = StructureValidator()
    final_setups = struct_validator.validate(candles, validated_impulses, all_swings)
    
    print(f"\nFinal Structure-Confirmed Setups: {len(final_setups)}")
    print(f"Setup Confirmation Rate: {((len(final_setups) / len(validated_impulses) * 100) if len(validated_impulses) > 0 else 0):.1f}%")

    if final_setups:
        print("\nLast 3 Confirmed Setups:")
        for s in final_setups[-3:]:
            print(f"- Sweep {s.sweep_direction} at {s.sweep_candle_index}")
            print(f"  Level: {s.broken_level_price:.2f} (formed at {s.broken_level_index})")
            print(f"  Confirmed break at: {s.confirmation_candle_index}")

        # Verification of logic
        sample = final_setups[-1]
        
        # Rule 1: Level after Sweep
        if sample.broken_level_index > sample.sweep_candle_index:
            print(f"\n✅ Level Formation PASSED: {sample.broken_level_index} > {sample.sweep_candle_index}")
        else:
            print(f"\n❌ Level Formation FAILED")
            
        # Rule 2: Break after Level
        if sample.confirmation_candle_index > sample.broken_level_index:
            print(f"✅ Break Chronology PASSED: {sample.confirmation_candle_index} > {sample.broken_level_index}")
        else:
            print(f"❌ Break Chronology FAILED")
            
        # Rule 3: Close check
        c_confirm = candles[sample.confirmation_candle_index]
        if sample.sweep_direction == "LONG":
            if c_confirm.close > sample.broken_level_price:
                print(f"✅ Close Rule PASSED: {c_confirm.close:.2f} > {sample.broken_level_price:.2f}")
            else:
                print(f"❌ Close Rule FAILED")
        else:
            if c_confirm.close < sample.broken_level_price:
                print(f"✅ Close Rule PASSED: {c_confirm.close:.2f} < {sample.broken_level_price:.2f}")
            else:
                print(f"❌ Close Rule FAILED")

if __name__ == "__main__":
    verify_structure()
