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
from risk.exit_manager import ExitManager

def run_diagnostic():
    data_file = "data/BTCUSD_1h_clean.csv"
    if not os.path.exists(data_file):
        print("Data file not found.")
        return

    candles = DataLoader.load_candles(data_file)
    
    # Initialize components
    swing_detector = SwingDetector(lookback=3)
    sweep_detector = SweepDetector()
    vt_filter = VolumeTrapFilter(threshold=0.05)
    fvg_detector = FVGDetector()
    imp_validator = ImpulseValidator()
    struct_validator = StructureValidator()
    entry_engine = EntryEngine()
    stop_logic = StopPlacementLogic()
    exit_manager = ExitManager(min_rr=2.0)

    # Counters
    stats = {
        "raw_sweeps": 0,
        "passed_volume_trap": 0,
        "passed_fvg_impulse": 0,
        "passed_mss": 0,
        "passed_rr_filter": 0
    }

    # Step-by-step processing (batch-like for diagnostic speed)
    swing_detector.update(candles)
    swings = swing_detector.get_swings()
    
    sweep_detector.update(candles, swings)
    raw_sweeps = sweep_detector.get_sweeps()
    stats["raw_sweeps"] = len(raw_sweeps)
    
    quiet_sweeps = vt_filter.filter(candles, raw_sweeps)
    stats["passed_volume_trap"] = len(quiet_sweeps)
    
    fvg_detector.update(candles)
    fvgs = fvg_detector.get_fvgs()
    
    impulses = imp_validator.validate(quiet_sweeps, fvgs)
    stats["passed_fvg_impulse"] = len(impulses)
    
    confirmed_setups = struct_validator.validate(candles, impulses, swings)
    stats["passed_mss"] = len(confirmed_setups)
    
    # RR Filtering
    entries = entry_engine.generate_signals(confirmed_setups, impulses)
    stops = stop_logic.calculate_stops(entries)
    plans = exit_manager.generate_trade_plans(entries, stops, swings)
    stats["passed_rr_filter"] = len(plans)

    print("\n--- STRATEGY BOTTLENECK DIAGNOSIS ---")
    print(f"Total Candles:       {len(candles)}")
    print(f"1. Raw Sweeps:       {stats['raw_sweeps']}")
    print(f"2. Volume Trap (20%): {stats['passed_volume_trap']} (Pass Rate: {stats['passed_volume_trap']/max(1,stats['raw_sweeps']):.1%})")
    print(f"3. FVG Impulse:      {stats['passed_fvg_impulse']} (Pass Rate: {stats['passed_fvg_impulse']/max(1,stats['passed_volume_trap']):.1%})")
    print(f"4. MSS (Structure):  {stats['passed_mss']} (Pass Rate: {stats['passed_mss']/max(1,stats['passed_fvg_impulse']):.1%})")
    print(f"5. RR Filter (2.0):  {stats['passed_rr_filter']} (Pass Rate: {stats['passed_rr_filter']/max(1,stats['passed_mss']):.1%})")
    
    # NEW: Print raw dict to avoid formatting issues
    print(f"\nRAW_STATS: {stats}")
    
    print("\n--- CONCLUSION ---")
    if stats['passed_volume_trap'] < stats['raw_sweeps'] * 0.1:
        print("CRITICAL BOTTLENECK: Volume Trap is extremely restrictive.")
    if stats['passed_mss'] < stats['passed_fvg_impulse'] * 0.5:
        print("SIGNIFICANT BOTTLENECK: Market Structure Shift (MSS) is filtering many setups.")

if __name__ == "__main__":
    run_diagnostic()
