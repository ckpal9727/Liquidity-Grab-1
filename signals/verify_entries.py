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
from signals.entry_engine import EntryEngine

def verify_entries():
    data_file = "data/BTCUSD_1h.csv"
    if not os.path.exists(data_file):
        print(f"Data file {data_file} not found.")
        return

    # 1. Pipeline execution
    candles = DataLoader.load_candles(data_file)
    
    swing_detector = SwingDetector(lookback=3)
    swing_detector.update(candles)
    all_swings = swing_detector.get_swings()
    
    sweep_detector = SweepDetector()
    sweep_detector.update(candles, all_swings)
    raw_sweeps = sweep_detector.get_sweeps()
    
    vt_filter = VolumeTrapFilter(threshold=0.05)
    quiet_sweeps = vt_filter.filter(candles, raw_sweeps)
    
    fvg_detector = FVGDetector()
    fvg_detector.update(candles)
    all_fvgs = fvg_detector.get_fvgs()
    
    imp_validator = ImpulseValidator()
    validated_impulses = imp_validator.validate(quiet_sweeps, all_fvgs)
    
    struct_validator = StructureValidator()
    confirmed_setups = struct_validator.validate(candles, validated_impulses, all_swings)
    
    print(f"Total Confirmed Setups: {len(confirmed_setups)}")

    # 2. Entry Signal Generation (Step 9)
    # Testing Option A (Boundary)
    engine = EntryEngine(use_50_percent=False)
    entry_signals = engine.generate_signals(confirmed_setups, validated_impulses)
    
    print(f"Total Entry Signals: {len(entry_signals)}")

    if entry_signals:
        print("\nLast 3 Entry Signals:")
        for sig in entry_signals[-3:]:
            print(f"- {sig.direction} LIMIT at {sig.entry_price:.2f} (Swept: {sig.swept_level_price:.2f})")
            print(f"  FVG Range: [{sig.fvg_lower:.2f}, {sig.fvg_upper:.2f}] (Index {sig.fvg_index})")
            print(f"  Timestamp: {sig.signal_timestamp}")

        # Logic Check
        sample = entry_signals[-1]
        
        # Rule: For Long, entry_price must be FVG lower (if not 50%)
        if sample.direction == "LONG":
            if abs(sample.entry_price - sample.fvg_lower) < 0.01:
                print("\n✅ Entry Price Logic PASSED (Long boundary match)")
            else:
                print("\n❌ Entry Price Logic FAILED")
        else:
            if abs(sample.entry_price - sample.fvg_upper) < 0.01:
                print("\n✅ Entry Price Logic PASSED (Short boundary match)")
            else:
                print("\n❌ Entry Price Logic FAILED")

if __name__ == "__main__":
    verify_entries()
