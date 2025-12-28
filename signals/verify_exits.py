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

def verify_exits():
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
    
    stop_logic = StopPlacementLogic(buffer_pct=0.001)
    stops = stop_logic.calculate_stops(entry_signals)

    # 2. Exit Management (Step 11)
    exit_manager = ExitManager(risk_per_trade=0.01, min_rr=2.0)
    trade_plans = exit_manager.generate_trade_plans(entry_signals, stops, all_swings)
    
    print(f"Total Confirmed Setups: {len(confirmed_setups)}")
    print(f"Total Valid Trade Plans (Min RR 1:2): {len(trade_plans)}")
    print(f"RR Filter Rejection Rate: {((len(confirmed_setups) - len(trade_plans)) / len(confirmed_setups) * 100):.1f}% if setups > 0 else 0")

    if trade_plans:
        print("\nLast 3 Trade Plans:")
        for p in trade_plans[-3:]:
            print(f"- {p.direction} | Entry: {p.entry_price:.2f} | Stop: {p.stop_price:.2f}")
            print(f"  TP1 (Partial): {p.tp1_price:.2f} | TP2 (Main): {p.tp2_price:.2f}")
            print(f"  Expected RR: {p.expected_rr:.2f}")

        # Logic Check
        sample = trade_plans[-1]
        
        # Rule 1: TP1 direction
        if sample.direction == "LONG":
            if sample.tp1_price > sample.entry_price:
                print("\n✅ TP1 Logic PASSED (Long)")
            else:
                print("\n❌ TP1 Logic FAILED")
        else:
            if sample.tp1_price < sample.entry_price:
                print("\n✅ TP1 Logic PASSED (Short)")
            else:
                print("\n❌ TP1 Logic FAILED")
                
        # Rule 2: Min RR
        if sample.expected_rr >= 2.0:
            print(f"✅ RR Constraint PASSED: {sample.expected_rr:.2f} >= 2.0")
        else:
            print(f"❌ RR Constraint FAILED: {sample.expected_rr:.2f} < 2.0")

if __name__ == "__main__":
    verify_exits()
