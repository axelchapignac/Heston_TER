import pandas as pd

from heston_project.implied_vol.surface import build_call_iv_surface


def test_build_call_iv_surface_returns_expected_columns() -> None:
    frame = pd.DataFrame(
        {
            "date": ["2024-01-02", "2024-01-02"],
            "expiration": ["2024-01-12", "2024-01-12"],
            "strike": [100.0, 100.0],
            "bid": [5.9, 0.9],
            "ask": [6.1, 1.1],
            "type": ["call", "put"],
            "volume": [10, 8],
            "open_interest": [20, 25],
        }
    )
    surface = build_call_iv_surface(frame, rate=0.0)
    assert len(surface) == 1
    assert {"moneyness", "maturity", "implied_volatility_nr", "spot", "rate"}.issubset(surface.columns)
