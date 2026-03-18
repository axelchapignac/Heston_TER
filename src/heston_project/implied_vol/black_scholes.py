"""Black-Scholes pricing utilities."""

from math import erf, exp, log, pi, sqrt


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def _norm_pdf(x: float) -> float:
    return exp(-0.5 * x**2) / sqrt(2.0 * pi)


def _d1(spot: float, strike: float, maturity: float, rate: float, sigma: float) -> float:
    sigma_root_t = sigma * sqrt(maturity)
    return (log(spot / strike) + (rate + 0.5 * sigma**2) * maturity) / sigma_root_t


def call_price(spot: float, strike: float, maturity: float, rate: float, sigma: float) -> float:
    """Return the Black-Scholes call price."""
    if maturity <= 0.0 or sigma <= 0.0:
        return max(spot - strike, 0.0)

    sigma_root_t = sigma * sqrt(maturity)
    d1 = _d1(spot=spot, strike=strike, maturity=maturity, rate=rate, sigma=sigma)
    d2 = d1 - sigma_root_t
    return spot * _norm_cdf(d1) - strike * exp(-rate * maturity) * _norm_cdf(d2)


def call_vega(spot: float, strike: float, maturity: float, rate: float, sigma: float) -> float:
    """Return the Black-Scholes Vega for a call option."""
    if maturity <= 0.0 or sigma <= 0.0:
        return 0.0

    d1 = _d1(spot=spot, strike=strike, maturity=maturity, rate=rate, sigma=sigma)
    return spot * sqrt(maturity) * _norm_pdf(d1)
