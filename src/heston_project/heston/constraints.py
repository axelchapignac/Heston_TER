"""Analytical constraints related to the Heston parameters."""


def satisfies_feller(kappa: float, theta: float, xi: float) -> bool:
    """Return True when the Feller condition is satisfied."""
    return 2.0 * kappa * theta >= xi**2
