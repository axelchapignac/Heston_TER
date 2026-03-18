"""Data cleaning helpers for option datasets."""

from math import exp

import pandas as pd


def flatten_option_days(data: list[list[dict]]) -> pd.DataFrame:
    """Flatten a nested list of option observations into a DataFrame."""
    rows = [option for day in data for option in day]
    return pd.DataFrame(rows)


def standardize_option_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with normalized date columns when they are available."""
    cleaned = frame.copy()

    numeric_columns = (
        "strike",
        "last",
        "mark",
        "bid",
        "bid_size",
        "ask",
        "ask_size",
        "volume",
        "open_interest",
        "implied_volatility",
        "delta",
        "gamma",
        "theta",
        "vega",
        "rho",
    )
    for column in numeric_columns:
        if column in cleaned.columns:
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    for column in ("date", "expiration"):
        if column in cleaned.columns:
            cleaned[column] = pd.to_datetime(cleaned[column], errors="coerce")
    return cleaned


def summarize_option_frame(frame: pd.DataFrame) -> dict[str, object]:
    """Build a compact summary useful during exploratory cleaning."""
    summary: dict[str, object] = {
        "row_count": int(len(frame)),
        "column_count": int(len(frame.columns)),
        "columns": list(frame.columns),
    }

    for column in ("date", "expiration"):
        if column in frame.columns:
            valid_values = frame[column].dropna()
            if not valid_values.empty:
                summary[f"{column}_min"] = valid_values.min()
                summary[f"{column}_max"] = valid_values.max()

    return summary


def prepare_option_market_frame(frame: pd.DataFrame, trading_days_per_year: int = 252) -> pd.DataFrame:
    """Prepare the market dataset needed for implied volatility extraction."""
    prepared = standardize_option_frame(frame)

    if {"bid", "ask"}.issubset(prepared.columns):
        prepared["mid_price"] = 0.5 * (prepared["bid"] + prepared["ask"])
    elif "mark" in prepared.columns:
        prepared["mid_price"] = prepared["mark"]
    else:
        raise ValueError("Option frame must contain bid/ask or mark columns.")

    if {"expiration", "date"}.issubset(prepared.columns):
        day_count = (prepared["expiration"] - prepared["date"]).dt.days
        prepared["maturity"] = day_count / trading_days_per_year
    else:
        raise ValueError("Option frame must contain date and expiration columns.")

    prepared = prepared.dropna(subset=["strike", "mid_price", "maturity"])
    prepared = prepared[prepared["mid_price"] > 0.0]
    prepared = prepared[prepared["maturity"] > 0.0]
    if {"bid", "ask"}.issubset(prepared.columns):
        prepared = prepared[prepared["ask"] >= prepared["bid"]]
    return prepared


def estimate_spot_from_parity(frame: pd.DataFrame, rate: float) -> pd.DataFrame:
    """Estimate the underlying spot by date using call-put parity on mid prices."""
    required = {"date", "expiration", "strike", "type", "mid_price", "maturity"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns for spot estimation: {sorted(missing)}")

    parity_frame = frame[
        ["date", "expiration", "strike", "type", "mid_price", "maturity"]
    ].copy()
    parity_frame["type"] = parity_frame["type"].str.lower()

    calls = parity_frame[parity_frame["type"] == "call"].rename(columns={"mid_price": "call_mid"})
    puts = parity_frame[parity_frame["type"] == "put"].rename(columns={"mid_price": "put_mid"})

    merged = calls.merge(
        puts[["date", "expiration", "strike", "put_mid"]],
        on=["date", "expiration", "strike"],
        how="inner",
    )
    if merged.empty:
        raise ValueError("Unable to estimate spot: no matched call-put pairs found.")

    merged["spot_estimate"] = (
        merged["call_mid"] - merged["put_mid"] + merged["strike"] * merged["maturity"].map(lambda t: exp(-rate * t))
    )

    daily_spot = merged.groupby("date", as_index=False)["spot_estimate"].median()
    daily_spot = daily_spot.rename(columns={"spot_estimate": "spot"})
    return daily_spot
