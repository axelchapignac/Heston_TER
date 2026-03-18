from heston_project.implied_vol.black_scholes import call_price


def test_black_scholes_call_price_is_positive() -> None:
    price = call_price(spot=100.0, strike=100.0, maturity=1.0, rate=0.02, sigma=0.2)
    assert price > 0.0
