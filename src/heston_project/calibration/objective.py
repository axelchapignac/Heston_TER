"""Calibration objective definitions."""


def squared_error(market_value: float, model_value: float) -> float:
    """Return a simple squared pricing or volatility error."""
    return (market_value - model_value) ** 2
