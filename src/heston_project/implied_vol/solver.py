"""Numerical inversion routines for implied volatility."""

from math import exp, sqrt

from heston_project.implied_vol.black_scholes import call_price, call_vega


def _validate_call_price(price: float, spot: float, strike: float, maturity: float, rate: float) -> None:
    discounted_strike = strike * exp(-rate * maturity)
    lower_bound = max(spot - discounted_strike, 0.0)
    upper_bound = spot
    if not lower_bound <= price <= upper_bound:
        raise ValueError(
            f"Call price {price} violates Black-Scholes bounds [{lower_bound}, {upper_bound}]."
        )


def solve_call_iv_newton(
    price: float,
    spot: float,
    strike: float,
    maturity: float,
    rate: float,
    initial_guess: float = 0.2,
    tolerance: float = 1e-8,
    max_iterations: int = 100,
) -> float:
    """Solve for call implied volatility with Newton-Raphson."""
    if spot <= 0.0 or strike <= 0.0:
        raise ValueError("Spot and strike must be strictly positive.")
    if maturity <= 0.0:
        raise ValueError("Maturity must be strictly positive.")

    _validate_call_price(price=price, spot=spot, strike=strike, maturity=maturity, rate=rate)

    sigma = max(initial_guess, 1e-4)
    for _ in range(max_iterations):
        model_price = call_price(spot=spot, strike=strike, maturity=maturity, rate=rate, sigma=sigma)
        diff = model_price - price
        if abs(diff) < tolerance:
            return sigma

        vega = call_vega(spot=spot, strike=strike, maturity=maturity, rate=rate, sigma=sigma)
        if vega <= 1e-10:
            raise ValueError("Newton-Raphson failed because Vega is too small.")

        sigma = sigma - diff / vega
        sigma = max(sigma, 1e-8)

    raise ValueError("Newton-Raphson did not converge within the maximum number of iterations.")


def initial_iv_guess(price: float, spot: float, maturity: float) -> float:
    """Return a simple starting value for Newton-Raphson."""
    if maturity <= 0.0 or spot <= 0.0:
        return 0.2
    return max(sqrt(2.0 * 3.141592653589793 / maturity) * price / spot, 0.05)


def solve_call_iv(price: float, spot: float, strike: float, maturity: float, rate: float) -> float:
    """Backward-compatible alias using Newton-Raphson."""
    guess = initial_iv_guess(price=price, spot=spot, maturity=maturity)
    return solve_call_iv_newton(
        price=price,
        spot=spot,
        strike=strike,
        maturity=maturity,
        rate=rate,
        initial_guess=guess,
    )
