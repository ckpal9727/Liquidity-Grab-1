from typing import List, Dict, Any
import numpy as np
from models.candle import Candle
from models.trade import Trade

class RobustnessAnalyzer:
    """
    Analyzes strategy performance across different regimes and parameter settings.
    """
    
    @staticmethod
    def classify_regimes(candles: List[Candle], window: int = 20) -> List[str]:
        """
        Classifies market into TRENDING or RANGING based on ATR-normalized body size.
        """
        if len(candles) < window:
            return ["UNKNOWN"] * len(candles)
            
        regimes = []
        # Simple Logic: If price range over window is > 2*Avg range, it's trending
        for i in range(len(candles)):
            if i < window:
                regimes.append("UNKNOWN")
                continue
                
            slice = candles[i-window:i]
            highs = [c.high for c in slice]
            lows = [c.low for c in slice]
            
            total_range = max(highs) - min(lows)
            avg_candle_size = np.mean([c.high - c.low for c in slice])
            
            if total_range > (avg_candle_size * (window / 2)):
                regimes.append("TRENDING")
            else:
                regimes.append("RANGING")
                
        return regimes

    @staticmethod
    def analyze_by_regime(trades: List[Trade], regimes: List[str]) -> Dict[str, Any]:
        """Groups trade results by the regime they occurred in."""
        results = {"TRENDING": [], "RANGING": []}
        
        for t in trades:
            # Using entry_index to get regime
            regime = regimes[t.entry_index]
            if regime in results:
                results[regime].append(t.realized_R)
                
        summary = {}
        for regime, r_values in results.items():
            if r_values:
                summary[regime] = {
                    "count": len(r_values),
                    "avg_r": np.mean(r_values),
                    "win_rate": len([r for r in r_values if r > 0]) / len(r_values)
                }
        return summary
