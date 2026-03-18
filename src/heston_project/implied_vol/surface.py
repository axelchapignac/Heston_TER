"""Build implied volatility surfaces from option market data."""

import pandas as pd

from heston_project.data.cleaning import estimate_spot_from_parity, prepare_option_market_frame
from heston_project.implied_vol.solver import solve_call_iv


def build_call_iv_surface(
    option_frame: pd.DataFrame,
    rate: float,
    trading_days_per_year: int = 252,
    observation_date: str | None = None,
) -> pd.DataFrame:
    """Return a call implied-volatility surface for one observation date."""
    prepared = prepare_option_market_frame(option_frame, trading_days_per_year=trading_days_per_year)
    selected_date = pd.Timestamp(observation_date) if observation_date is not None else prepared["date"].max()
    prepared = prepared[prepared["date"] == selected_date].copy()
    if prepared.empty:
        raise ValueError(f"No option data found for observation date {selected_date}.")

    daily_spot = estimate_spot_from_parity(prepared, rate=rate)
    enriched = prepared.merge(daily_spot, on="date", how="left")

    calls = enriched[enriched["type"].str.lower() == "call"].copy()
    calls = calls.dropna(subset=["spot"])
    calls = calls[calls["spot"] > 0.0]
    if "implied_volatility" not in calls.columns:
        calls["implied_volatility"] = pd.NA
    calls["rate"] = rate
    calls["moneyness"] = calls["strike"] / calls["spot"]

    def _solve(row: pd.Series) -> float | None:
        try:
            return solve_call_iv(
                price=float(row["mid_price"]),
                spot=float(row["spot"]),
                strike=float(row["strike"]),
                maturity=float(row["maturity"]),
                rate=rate,
            )
        except ValueError:
            return None

    calls["implied_volatility_nr"] = calls.apply(_solve, axis=1)
    calls = calls.dropna(subset=["implied_volatility_nr"]).copy()
    return calls[
        [
            "date",
            "expiration",
            "spot",
            "rate",
            "strike",
            "maturity",
            "moneyness",
            "mid_price",
            "implied_volatility_nr",
            "implied_volatility",
            "volume",
            "open_interest",
        ]
    ].sort_values(["date", "maturity", "strike"])
