from typing import Literal

class PositionSizer:
    """
    Calculates trade quantity based on account balance and risk-per-trade.
    """
    
    @staticmethod
    def calculate_quantity(balance: float, risk_pct: float, entry_price: float, stop_price: float) -> float:
        """
        Args:
            balance: Current account balance.
            risk_pct: Percentage of balance to risk (e.g., 0.01 for 1%).
            entry_price: Planned entry price.
            stop_price: Protective stop loss price.
            
        Returns:
            The calculated quantity (size) of the asset.
        """
        risk_per_unit = abs(entry_price - stop_price)
        if risk_per_unit == 0:
            return 0.0
            
        risk_amount = balance * risk_pct
        quantity = risk_amount / risk_per_unit
        
        return quantity
