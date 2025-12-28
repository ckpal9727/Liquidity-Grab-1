import sys
import os

# Add project root to path for direct execution support
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from typing import List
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
from risk.position_sizer import PositionSizer
from execution.simulator import ExecutionSimulator
from models.candle import Candle

from analysis.metrics import StrategyMetrics
from analysis.robustness import RobustnessAnalyzer

class BacktestRunner:
    """
    Orchestrates the chronological processing of candles through the full strategy.
    """
    
    def __init__(self, initial_balance: float = 10000.0, volume_threshold: float = 0.20):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        
        # Components
        self.swing_detector = SwingDetector(lookback=3)
        self.sweep_detector = SweepDetector()
        self.vt_filter = VolumeTrapFilter(threshold=volume_threshold)
        self.fvg_detector = FVGDetector()
        self.imp_validator = ImpulseValidator()
        self.struct_validator = StructureValidator()
        self.entry_engine = EntryEngine()
        self.stop_logic = StopPlacementLogic()
        self.exit_manager = ExitManager()
        self.simulator = ExecutionSimulator()
        self.regimes = []

    def run(self, data_path: str):
        """
        Main execution loop.
        """
        candles = DataLoader.load_candles(data_path)
        self.regimes = RobustnessAnalyzer.classify_regimes(candles)
        
        # We process candle by candle to ensure zero look-ahead
        for i in range(len(candles)):
            current_candles = candles[:i+1]
            current_candle = candles[i]
            
            # 1. Indicator/Signal updates (only what is needed per candle)
            # Some components can batch, but for absolute safety we update state
            
            # Step 1: Execute simulation first (process orders from PREVIOUS candle signals)
            self.simulator.process_candle(current_candle, i)
            
            # Step 2: Detection and Signal Generation
            # Indicators MUST update every candle to maintain state
            self.swing_detector.update(current_candles)
            self.fvg_detector.update(current_candles)
            
            # Optimization: only run entry full logic if we don't have an active trade or limit
            if not self.simulator.active_trade and not self.simulator.pending_limit:
                swings = self.swing_detector.get_swings()
                
                self.sweep_detector.update(current_candles, swings)
                sweeps = self.sweep_detector.get_sweeps()
                
                quiet_sweeps = self.vt_filter.filter(current_candles, sweeps)
                
                fvgs = self.fvg_detector.get_fvgs()
                
                validated_impulses = self.imp_validator.validate(quiet_sweeps, fvgs)
                
                confirmed_setups = self.struct_validator.validate(current_candles, validated_impulses, swings)
                
                # Check for NEW confirmation on THIS candle
                new_confirmations = [s for s in confirmed_setups if s.confirmation_candle_index == i]
                
                if new_confirmations:
                    # Generate Entry, Stop, and Exit Plan
                    entries = self.entry_engine.generate_signals(new_confirmations, validated_impulses)
                    stops = self.stop_logic.calculate_stops(entries)
                    plans = self.exit_manager.generate_trade_plans(entries, stops, swings)
                    
                    if plans:
                        # Place FIRST valid plan as pending limit
                        plan = plans[0]
                        self.simulator.pending_limit = plan
                        
        return self.simulator.closed_trades

    def report(self, trades):
        """
        Comprehensive statistical performance report.
        """
        if not trades:
            print("No trades executed.")
            return
            
        # 1. Core Metrics
        metrics = StrategyMetrics.calculate_trade_metrics(trades)
        dd_metrics = StrategyMetrics.calculate_drawdown(trades)
        
        print(f"--- CORE PERFORMANCE (R-Multiples) ---")
        print(f"Total Trades:    {metrics['total_trades']}")
        print(f"Win Rate:        {metrics['win_rate']*100:.1f}%")
        print(f"Expectancy:      {metrics['expectancy']:.2f} R")
        print(f"Profit Factor:   {metrics['profit_factor']:.2f}")
        print(f"Total Return:    {metrics['total_r']:.2f} R")
        
        # Currency P&L assuming fixed risk of 1% (or what's configured)
        risk_pct = self.exit_manager.risk_per_trade 
        total_pnl = self.initial_balance * risk_pct * metrics['total_r']
        print(f"Total Net P&L:   ${total_pnl:,.2f} (Init: ${self.initial_balance:,.0f})")
        
        print(f"Max Drawdown:    {dd_metrics['max_drawdown_r']:.2f} R")
        print(f"Max Losing Streak: {dd_metrics['max_consecutive_losses']}")
        
        # 2. Regime Analysis
        if self.regimes:
            regime_stats = RobustnessAnalyzer.analyze_by_regime(trades, self.regimes)
            print(f"\n--- REGIME ANALYSIS ---")
            for regime, stats in regime_stats.items():
                print(f"{regime:10}: {stats['count']} trades | WR: {stats['win_rate']*100:.1f}% | Avg R: {stats['avg_r']:.2f}")

        # 3. Session Analysis
        session_stats = StrategyMetrics.group_by_session(trades)
        print(f"\n--- SESSION PERFORMANCE ---")
        for session, stats in session_stats.items():
            print(f"{session:10}: WR: {stats['win_rate']*100:.1f}% | Expectancy: {stats['expectancy']:.2f}")
