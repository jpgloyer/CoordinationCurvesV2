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
    def get_major_ticks(min_exponent=-3, max_exponent=5):
        """Generate one labeled tick per decade."""
        return [10 ** exponent for exponent in range(min_exponent, max_exponent + 1)]

    @staticmethod
    def get_minor_ticks(min_exponent=-3, max_exponent=5):
        """Generate the unlabeled subdivisions between decade ticks."""
        return [
            multiplier * (10 ** exponent)
            for exponent in range(min_exponent, max_exponent + 1)
            for multiplier in range(2, 10)
        ]

    @staticmethod
    def format_tick(x, pos=None):
        """Format tick labels, removing unnecessary decimals."""
        if x <= 0:
            return ""
        return f"{x:g}"
