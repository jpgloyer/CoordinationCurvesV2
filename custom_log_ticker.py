import os
import sys


class CustomLogTicker:
    """Custom tick locator and formatter for log-log plots.
    Pattern: 0.1-0.9, 1-9, 10-90, 100-900, 1000-9000, etc.
    """
    @staticmethod
    def get_ticks():
        """Generate tick positions following the pattern: 0.1-0.9, 1-9, 10-90, 100-900, 1000..."""
        ticks = []
        # Start from 0.1 and go up to very large numbers
        for decade_exp in range(-1, 5):  # 10^-1 to 10^4
            decade_base = 10 ** decade_exp
            # Add 1-9 of this decade
            for i in range(1, 10):
                ticks.append(i * decade_base)
        return ticks
    
    @staticmethod
    def format_tick(x, pos=None):
        """Format tick labels, removing unnecessary decimals."""
        if x >= 1:
            return f"{int(x)}" if x == int(x) else f"{x:.1f}"
        elif x < 1 and x >= 0.1:
            return f"{x:.1f}"
        else:
            return f"{x:.2f}"
