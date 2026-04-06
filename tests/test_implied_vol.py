import pandas as pd

from data_cleaning import prepare_option_data
from implied_vol import (
    build_call_surface,
    build_smile_slice,
    call_price,
    estimate_spot_from_parity,
    rank_smile_candidates,
    rank_surface_dates,
    solve_call_iv_newton,
)


def test_estimate_spot_from_parity_recovers_spot() -> None:
    frame = pd.DataFrame(
        {
            "date": ["2024-01-02", "2024-01-02"],
            "expiration": ["2024-01-12", "2024-01-12"],
            "strike": [100.0, 100.0],
            "bid": [5.9, 0.9],
            "ask": [6.1, 1.1],
            "type": ["call", "put"],
        }
    )
    prepared = prepare_option_data(frame)
    estimated = estimate_spot_from_parity(prepared, rate=0.0)
    assert abs(estimated.iloc[0]["spot"] - 105.0) < 1e-8


def test_newton_solver_recovers_sigma() -> None:
    sigma = 0.25
    price = call_price(spot=100.0, strike=100.0, maturity=1.0, rate=0.01, sigma=sigma)
    solved = solve_call_iv_newton(price=price, spot=100.0, strike=100.0, maturity=1.0, rate=0.01)
    assert abs(solved - sigma) < 1e-6


def test_surface_and_smile_builders_work() -> None:
    frame = pd.DataFrame(
        {
            "date": ["2024-09-27", "2024-09-27"],
            "expiration": ["2024-10-18", "2024-10-18"],
            "strike": [100.0, 100.0],
            "bid": [6.0, 1.0],
            "ask": [6.2, 1.2],
            "type": ["call", "put"],
            "volume": [10, 8],
            "open_interest": [20, 25],
        }
    )
    surface = build_call_surface(frame, observation_date="2024-09-27", rate=0.055)
    smile = build_smile_slice(frame, observation_date="2024-09-27", expiration="2024-10-18", rate=0.055)
    assert len(surface) == 1
    assert len(smile) == 1
    assert {"moneyness", "maturity", "implied_volatility_nr", "rate"}.issubset(surface.columns)


def test_rankings_prefer_dates_with_more_data() -> None:
    frame = pd.DataFrame(
        {
            "date": ["2024-08-06", "2024-08-06", "2024-08-07"],
            "expiration": ["2024-10-18", "2024-10-18", "2024-10-18"],
            "strike": [100.0, 110.0, 100.0],
            "bid": [5.0, 2.0, 5.0],
            "ask": [5.2, 2.2, 5.2],
            "type": ["call", "call", "call"],
        }
    )
    prepared = prepare_option_data(frame)
    surface_ranking = rank_surface_dates(prepared, top_n=2)
    smile_ranking = rank_smile_candidates(prepared, target_maturity=0.25, maturity_min=0.18, maturity_max=0.32, top_n=2)
    assert surface_ranking.iloc[0]["date"] == pd.Timestamp("2024-08-06")
    assert smile_ranking.iloc[0]["date"] == pd.Timestamp("2024-08-06")
