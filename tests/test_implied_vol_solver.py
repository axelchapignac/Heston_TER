import pytest

from heston_project.implied_vol.black_scholes import call_price
from heston_project.implied_vol.solver import solve_call_iv, solve_call_iv_newton


def test_implied_vol_solver_recovers_sigma() -> None:
    sigma = 0.25
    price = call_price(spot=100.0, strike=100.0, maturity=1.0, rate=0.01, sigma=sigma)
    solved = solve_call_iv(price=price, spot=100.0, strike=100.0, maturity=1.0, rate=0.01)
    assert abs(solved - sigma) < 1e-6


def test_newton_solver_rejects_invalid_call_price() -> None:
    with pytest.raises(ValueError):
        solve_call_iv_newton(price=200.0, spot=100.0, strike=100.0, maturity=1.0, rate=0.01)
