import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models.candle import Candle
from models.trade_plan import TradeManagementPlan
from execution.simulator import ExecutionSimulator

def verify_priority():
    print("--- Verifying Execution Priority (SL > TP) ---")
    sim = ExecutionSimulator()
    
    # 1. Setup a LONG Trade Management Plan
    # Entry: 50,000 | SL: 49,000 | TP1: 51,000 | TP2: 52,000
    plan = TradeManagementPlan(
        direction="LONG",
        entry_price=50000.0,
        stop_price=49000.0,
        tp1_price=51000.0,
        tp1_size_pct=0.5,
        tp2_price=52000.0,
        runner_enabled=False,
        runner_method=None,
        expected_rr=2.0,
        risk_pct=0.01,
        calculation_timestamp=datetime.now()
    )
    
    # 2. Fill the Order
    candle_fill = Candle(datetime.now(), 50500, 51000, 49500, 50000, 100)
    sim.pending_limit = plan
    sim.process_candle(candle_fill, 0)
    
    if sim.active_trade:
        print("✅ Entry Fill Successful")
    else:
        print("❌ Entry Fill Failed")
        return

    # 3. Create a "Death Candle" (touches both SL and TP2)
    # Range: 48,500 to 52,500
    death_candle = Candle(datetime.now(), 50000, 52500, 48500, 49000, 100)
    
    print("Processing Death Candle (Touches SL: 49k and TP2: 52k)...")
    sim.process_candle(death_candle, 1)
    
    if not sim.active_trade and len(sim.closed_trades) == 1:
        trade = sim.closed_trades[0]
        if trade.exit_reason == "SL":
            print(f"✅ Priority Rule PASSED: SL hit first. Exit Reason: {trade.exit_reason}")
            print(f"   Realized R: {trade.realized_R:.2f} (Expected approx -1.0)")
        else:
            print(f"❌ Priority Rule FAILED: TP hit instead of SL. Reason: {trade.exit_reason}")
    else:
        print("❌ Priority Rule FAILED: Trade still open or multiple trades found.")

if __name__ == "__main__":
    verify_priority()
