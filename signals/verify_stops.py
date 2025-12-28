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
from risk.stop_placement import StopPlacementLogic

def verify_stops():
    data_file = "data/BTCUSD_1h.csv"
    if not os.path.exists(data_file):
        print(f"Data file {data_file} not found.")
        return

    # 1. Full Pipeline execution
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
    
    entry_engine = EntryEngine(use_50_percent=False)
    entry_signals = entry_engine.generate_signals(confirmed_setups, validated_impulses)
    
    print(f"Total Entry Signals: {len(entry_signals)}")

    # 2. Stop Loss Calculation (Step 10)
    stop_logic = StopPlacementLogic(buffer_pct=0.001) # 0.1% buffer
    stops = stop_logic.calculate_stops(entry_signals)
    
    print(f"Total Stop Loss Definitions: {len(stops)}")

    if stops:
        print("\nLast 3 Stop Definitions:")
        # Display index and distance to entry
        for s in stops[-3:]:
            dist_pct = abs(s.entry_price - s.stop_price) / s.entry_price * 100
            print(f"- {s.direction} | Entry: {s.entry_price:.2f} | Stop: {s.stop_price:.2f} ({dist_pct:.2f}% distance)")
            print(f"  Swept Level: {s.swept_level_price:.2f} | FVG Ref: {s.fvg_reference_price:.2f}")

        # Deep Logic Check
        sample = stops[-1]
        buffer = sample.swept_level_price * 0.001
        
        if sample.direction == "LONG":
            conservative_level = min(sample.swept_level_price, sample.fvg_reference_price)
            expected_stop = conservative_level - (conservative_level * 0.001) # Logic uses protective_level for buffer
            if abs(sample.stop_price - expected_stop) < 0.01:
                print("\n✅ Stop Logic PASSED (Long conservative + buffer)")
            else:
                print(f"\n❌ Stop Logic FAILED: Expected {expected_stop:.2f}, got {sample.stop_price:.2f}")
        else:
            conservative_level = max(sample.swept_level_price, sample.fvg_reference_price)
            expected_stop = conservative_level + (conservative_level * 0.001)
            if abs(sample.stop_price - expected_stop) < 0.01:
                print("\n✅ Stop Logic PASSED (Short conservative + buffer)")
            else:
                print(f"\n❌ Stop Logic FAILED: Expected {expected_stop:.2f}, got {sample.stop_price:.2f}")

if __name__ == "__main__":
    verify_stops()
