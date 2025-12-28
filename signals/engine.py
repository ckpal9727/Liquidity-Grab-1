from typing import List, Optional
from models.candle import Candle
from models.signal import Signal, SignalDirection
from indicators.common import CommonIndicators
from indicators.structure import StructureIndicators
from indicators.pattern import PatternIndicators

class SignalEngine:
    """
    Determines if a trade should be taken at the current candle.
    Stateless: Recalculates logic based on history provided.
    """
    
    def check_signal(self, candles: List[Candle], current_index: int) -> Optional[Signal]:
        """
        Main entry point. Checks for Long and Short setups.
        """
        # Minimum history to find swings and setup
        if current_index < 50: 
            return None
            
        # Optimization: Only run full checks if we are locally 'interesting'
        # e.g. price is dropping (for long) or rising (for short)
        
        signal_long = self._check_long(candles, current_index)
        if signal_long:
            return signal_long

        signal_short = self._check_short(candles, current_index)
        if signal_short:
            return signal_short
            
        return None

    def _check_long(self, candles: List[Candle], idx: int) -> Optional[Signal]:
        # Parameters
        LOOKBACK = 100
        SWING_LEN = 5
        
        c = candles[idx]
        
        # 1. Are we in a potential entry zone? (Retracing)
        # We need to be inside a bullish FVG.
        
        valid_fvg = None
        # Scan back for recent Bullish FVGs (last 20 bars)
        for i in range(idx - 1, idx - 20, -1):
            if i < 3: break
            subset = candles[:i+1] # emulate detection at time i
            fvg = PatternIndicators.detect_fvg(subset)
            
            if fvg and fvg.is_bullish:
                # Check if this FVG is still valid (not fully violated?)
                # Simplification: Just check if we are in it now.
                # Valid FVG range: [bottom, top]
                if fvg.bottom <= c.low <= fvg.top:
                    valid_fvg = fvg
                    valid_fvg_idx = i
                    break
        
        if not valid_fvg:
            return None
            
        # 2. Did this FVG occur AFTER a Boss/MSS?
        # And was there a Sweep before that?
        
        # Search for Swing Low within LOOKBACK
        # We want the LAST major Swing Low that was swept.
        
        # This is expensive to search every tick.
        # Let's verify the sequence:
        # Sweep Low -> MSS Up -> FVG Created -> Retrace (Now)
        
        # Scan for Swing Low
        # We need a swing low OLDER than the FVG.
        # And we need a Sweep Event between Swing Low and FVG.
        
        # Let's simplify: Find if we have touched a Swing Low's level recently.
        
        last_swing_low = StructureIndicators.find_last_swing_low(candles, valid_fvg_idx - 1, left=SWING_LEN, right=SWING_LEN)
        
        if not last_swing_low:
            return None
            
        # Check if the Swing Low was 'swept'
        # A sweep means price went below swing_low.price but then we went up.
        # The sweep must happen between swing_low time and FVG time.
        
        swept = False
        sweep_low_price = last_swing_low.price
        
        # Find index of swing low (approximate or precise?)
        # last_swing_low.timestamp
        # We can iterate backwards from FVG index
        
        start_scan = valid_fvg_idx
        # We assume swing low happened before start_scan
        
        lowest_point = float('inf')
        
        # We need to find the specific sweep candle
        # Logic: Find the LOWEST point between SwingLow and FVG.
        # If Lowest Point < SwingLow.Price, we have a sweep.
        
        # Locate index of swing low
        # This is a bit inefficient (linear scan for timestamp), but safe.
        sl_index = -1
        for k in range(valid_fvg_idx, valid_fvg_idx - LOOKBACK, -1):
            if candles[k].timestamp == last_swing_low.timestamp:
                sl_index = k
                break
                
        if sl_index == -1:
            return None # Couldn't find the swing low index in range
            
        # Check for sweep in (sl_index, valid_fvg_idx)
        for k in range(sl_index + 1, valid_fvg_idx):
            if candles[k].low < last_swing_low.price:
                swept = True
                if candles[k].low < lowest_point:
                    lowest_point = candles[k].low
                    
        if not swept:
            return None
            
        # 3. Check for MSS (Structure Shift)
        # Did we break a Swing High after the lowest point of the sweep?
        # Lowest point index?
        # Scan for MSS: Price Close > Previous Swing High?
        
        # For MVP, if we have [Swing Low -> Sweep -> FVG -> Entry], it's strong enough.
        # The FVG itself usually implies impulsive move (often breaking structure).
        
        # Validation: Stop Loss should be below the Sweep Low.
        stop_loss = lowest_point
        if stop_loss >= c.close: # Invalid
             return None
             
        # Risk / Reward check or Filter
        # If stop is too far? Risk Engine handles sizing, but maybe we discard if RR is bad?
        # Signal Engine just reports logic.
        
        return Signal(
            timestamp=c.timestamp,
            direction=SignalDirection.LONG,
            entry_price=c.close,
            invalidation_level=stop_loss,
            metadata={
                "pattern": "LIQUIDITY_GRAB_FVG",
                "swing_low": last_swing_low.price,
                "fvg_idx": valid_fvg_idx
            }
        )

    def _check_short(self, candles: List[Candle], idx: int) -> Optional[Signal]:
        # Mirror of Long
        LOOKBACK = 100
        SWING_LEN = 5
        c = candles[idx]
        
        # 1. Check Bearish FVG
        valid_fvg = None
        valid_fvg_idx = -1
        for i in range(idx - 1, idx - 20, -1):
            if i < 3: break
            subset = candles[:i+1]
            fvg = PatternIndicators.detect_fvg(subset)
            
            if fvg and not fvg.is_bullish:
                if fvg.bottom <= c.high <= fvg.top: # Touched FVG (Bearish FVG range [bottom, top])
                # Bearish FVG: top=c0.low, bottom=c2.high. 
                # Gap is between bottom and top.
                    valid_fvg = fvg
                    valid_fvg_idx = i
                    break
        
        if not valid_fvg:
            return None
            
        # 2. Find Last Swing High
        last_swing_high = StructureIndicators.find_last_swing_high(candles, valid_fvg_idx - 1, left=SWING_LEN, right=SWING_LEN)
        
        if not last_swing_high:
            return None
            
        # 3. Check Sweep (High > Swing High)
        swept = False
        highest_point = float('-inf')
        
        sh_index = -1
        for k in range(valid_fvg_idx, valid_fvg_idx - LOOKBACK, -1):
            if candles[k].timestamp == last_swing_high.timestamp:
                sh_index = k
                break
                
        if sh_index == -1: return None
        
        for k in range(sh_index + 1, valid_fvg_idx):
            if candles[k].high > last_swing_high.price:
                swept = True
                if candles[k].high > highest_point:
                    highest_point = candles[k].high
                    
        if not swept:
            return None

        # Stop Loss above the Sweep High
        stop_loss = highest_point
        if stop_loss <= c.close:
            return None

        return Signal(
            timestamp=c.timestamp,
            direction=SignalDirection.SHORT,
            entry_price=c.close,
            invalidation_level=stop_loss,
            metadata={
                "pattern": "LIQUIDITY_GRAB_FVG",
                "swing_high": last_swing_high.price,
                "fvg_idx": valid_fvg_idx
            }
        )
