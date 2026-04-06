"""Helpers used in notebook 2 for implied-volatility analysis."""

from __future__ import annotations

from math import erf, exp, log, pi, sqrt

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.tri import Triangulation

from data_cleaning import prepare_option_data


def rank_surface_dates(prepared: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Rank observation dates by number of available calls."""
    calls = prepared[prepared["type"].str.lower() == "call"]
    ranking = calls.groupby("date").size().reset_index(name="count")
    return ranking.sort_values(["count", "date"], ascending=[False, True]).head(top_n)


def rank_smile_candidates(
    prepared: pd.DataFrame,
    target_maturity: float,
    maturity_min: float,
    maturity_max: float,
    top_n: int = 5,
) -> pd.DataFrame:
    """Rank smile candidates by number of calls and distance to target maturity."""
    calls = prepared[prepared["type"].str.lower() == "call"]
    ranking = calls.groupby(["date", "expiration", "maturity"]).size().reset_index(name="count")
    ranking = ranking[(ranking["maturity"] >= maturity_min) & (ranking["maturity"] <= maturity_max)].copy()
    ranking["distance_to_target"] = (ranking["maturity"] - target_maturity).abs()
    ranking = ranking.sort_values(
        ["count", "distance_to_target", "date", "maturity"],
        ascending=[False, True, True, True],
    )
    return ranking.head(top_n)


def estimate_spot_from_parity(prepared: pd.DataFrame, rate: float) -> pd.DataFrame:
    """Estimate the spot for each observation date using call-put parity."""
    parity = prepared[["date", "expiration", "strike", "type", "mid_price", "maturity"]].copy()
    parity["type"] = parity["type"].str.lower()

    calls = parity[parity["type"] == "call"].rename(columns={"mid_price": "call_mid"})
    puts = parity[parity["type"] == "put"].rename(columns={"mid_price": "put_mid"})
    merged = calls.merge(
        puts[["date", "expiration", "strike", "put_mid"]],
        on=["date", "expiration", "strike"],
        how="inner",
    )
    if merged.empty:
        raise ValueError("No matched call-put pairs found for spot estimation.")

    merged["spot_estimate"] = merged["call_mid"] - merged["put_mid"] + merged["strike"] * (-rate * merged["maturity"]).map(exp)
    return merged.groupby("date", as_index=False)["spot_estimate"].median().rename(columns={"spot_estimate": "spot"})


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def _norm_pdf(x: float) -> float:
    return exp(-0.5 * x**2) / sqrt(2.0 * pi)


def _d1(spot: float, strike: float, maturity: float, rate: float, sigma: float) -> float:
    return (log(spot / strike) + (rate + 0.5 * sigma**2) * maturity) / (sigma * sqrt(maturity))


def call_price(spot: float, strike: float, maturity: float, rate: float, sigma: float) -> float:
    """Black-Scholes call price."""
    if maturity <= 0.0 or sigma <= 0.0:
        return max(spot - strike, 0.0)

    d1 = _d1(spot, strike, maturity, rate, sigma)
    d2 = d1 - sigma * sqrt(maturity)
    return spot * _norm_cdf(d1) - strike * exp(-rate * maturity) * _norm_cdf(d2)


def call_vega(spot: float, strike: float, maturity: float, rate: float, sigma: float) -> float:
    """Black-Scholes vega."""
    if maturity <= 0.0 or sigma <= 0.0:
        return 0.0
    return spot * sqrt(maturity) * _norm_pdf(_d1(spot, strike, maturity, rate, sigma))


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
    """Invert Black-Scholes with Newton-Raphson."""
    lower_bound = max(spot - strike * exp(-rate * maturity), 0.0)
    upper_bound = spot
    if not lower_bound <= price <= upper_bound:
        raise ValueError("Option price is outside Black-Scholes bounds.")

    sigma = max(initial_guess, 1e-4)
    for _ in range(max_iterations):
        model_price = call_price(spot, strike, maturity, rate, sigma)
        error = model_price - price
        if abs(error) < tolerance:
            return sigma

        vega = call_vega(spot, strike, maturity, rate, sigma)
        if vega <= 1e-10:
            raise ValueError("Vega too small for Newton-Raphson.")

        sigma = max(sigma - error / vega, 1e-8)

    raise ValueError("Newton-Raphson did not converge.")


def build_call_surface(raw_options: pd.DataFrame, observation_date: str, rate: float) -> pd.DataFrame:
    """Build one call implied-volatility surface for one date and one manual rate."""
    prepared = prepare_option_data(raw_options)
    prepared = prepared[prepared["date"] == pd.Timestamp(observation_date)].copy()
    if prepared.empty:
        raise ValueError(f"No option data found for {observation_date}.")

    spot_by_date = estimate_spot_from_parity(prepared, rate)
    prepared = prepared.merge(spot_by_date, on="date", how="left")

    calls = prepared[prepared["type"].str.lower() == "call"].copy()
    calls = calls.dropna(subset=["spot"])
    calls = calls[calls["spot"] > 0.0]
    if "implied_volatility" not in calls.columns:
        calls["implied_volatility"] = pd.NA
    calls["rate"] = rate
    calls["moneyness"] = calls["strike"] / calls["spot"]

    def _solve(row: pd.Series) -> float | None:
        try:
            return solve_call_iv_newton(
                price=float(row["mid_price"]),
                spot=float(row["spot"]),
                strike=float(row["strike"]),
                maturity=float(row["maturity"]),
                rate=rate,
            )
        except ValueError:
            return None

    calls["implied_volatility_nr"] = calls.apply(_solve, axis=1)
    calls = calls.dropna(subset=["implied_volatility_nr"])
    return calls[[
        "date",
        "expiration",
        "spot",
        "strike",
        "maturity",
        "moneyness",
        "mid_price",
        "rate",
        "implied_volatility_nr",
        "implied_volatility",
        "volume",
        "open_interest",
    ]].sort_values(["maturity", "strike"]).reset_index(drop=True)


def build_smile_slice(raw_options: pd.DataFrame, observation_date: str, expiration: str, rate: float) -> pd.DataFrame:
    """Build one smile slice for one date, one expiration, and one manual rate."""
    surface = build_call_surface(raw_options, observation_date=observation_date, rate=rate)
    smile = surface[surface["expiration"] == pd.Timestamp(expiration)].copy()
    if smile.empty:
        raise ValueError(f"No smile data found for expiration {expiration} on {observation_date}.")
    return smile.sort_values("moneyness").reset_index(drop=True)


def plot_iv_surface(surface: pd.DataFrame, title: str) -> tuple[plt.Figure, plt.Axes]:
    """Plot the 3D implied-volatility surface."""
    if surface.empty:
        raise ValueError("Surface is empty.")

    figure = plt.figure(figsize=(10, 7))
    axis = figure.add_subplot(111, projection="3d")
    triangulation = Triangulation(surface["moneyness"], surface["maturity"])
    trisurf = axis.plot_trisurf(
        triangulation,
        surface["implied_volatility_nr"],
        cmap="viridis",
        linewidth=0.1,
        antialiased=True,
        alpha=0.92,
    )
    axis.view_init(elev=26, azim=-132)
    axis.set_xlabel("Moneyness (K / S)")
    axis.set_ylabel("Maturity")
    axis.set_zlabel("Implied Volatility")
    axis.set_title(title)
    figure.colorbar(trisurf, ax=axis, shrink=0.65, label="Implied Volatility")
    return figure, axis


def plot_iv_smile(smile: pd.DataFrame, title: str) -> tuple[plt.Figure, plt.Axes]:
    """Plot one smile."""
    if smile.empty:
        raise ValueError("Smile is empty.")

    figure, axis = plt.subplots(figsize=(9, 5))
    axis.plot(smile["moneyness"], smile["implied_volatility_nr"], color="#1f4e79", linewidth=1.6)
    axis.scatter(smile["moneyness"], smile["implied_volatility_nr"], color="#c44e52", s=18, alpha=0.75)
    axis.set_xlabel("Moneyness (K / S)")
    axis.set_ylabel("Implied Volatility")
    axis.set_title(title)
    return figure, axis
