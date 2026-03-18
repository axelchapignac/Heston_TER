"""Helpers for regime comparison experiments."""


def classify_feller_regime(kappa: float, theta: float, xi: float) -> str:
    """Return a textual label for the Feller regime."""
    return "satisfied" if 2.0 * kappa * theta >= xi**2 else "violated"
