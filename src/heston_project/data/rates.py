"""Risk-free rate helpers."""

import pandas as pd


def select_monthly_rate(rates: pd.DataFrame, observation_date: pd.Timestamp) -> float:
    """Return the monthly risk-free rate associated with the observation date."""
    if rates.empty:
        raise ValueError("Rate history is empty.")

    target_period = observation_date.to_period("M")
    monthly = rates.copy()
    monthly["period"] = monthly["date"].dt.to_period("M")
    matched = monthly[monthly["period"] == target_period]
    if matched.empty:
        raise ValueError(f"No risk-free rate available for month {target_period}.")

    return float(matched["rate"].iloc[0])
