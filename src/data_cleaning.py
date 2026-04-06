"""Helpers used in notebook 1 to load and clean the option dataset."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

SP500_DATA_DIR = Path(__file__).resolve().parents[1] / "Data" / "raw" / "sp500"
TRADING_DAYS_PER_YEAR = 252


def load_latest_option_file(data_dir: Path | None = None) -> tuple[Path, list]:
    """Load the latest SPY option JSON file."""
    directory = data_dir or SP500_DATA_DIR
    files = sorted(directory.glob("spy_options_data_*.json"))
    if not files:
        raise FileNotFoundError(f"No option files found in {directory}.")

    path = files[-1]
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return path, data


def flatten_option_days(data: list[list[dict]]) -> pd.DataFrame:
    """Flatten the nested JSON structure into one DataFrame."""
    return pd.DataFrame([option for day in data for option in day])


def prepare_option_data(frame: pd.DataFrame, trading_days_per_year: int = TRADING_DAYS_PER_YEAR) -> pd.DataFrame:
    """Create the cleaned market dataset used by the notebooks."""
    data = frame.copy()

    numeric_columns = [
        "strike",
        "last",
        "mark",
        "bid",
        "ask",
        "volume",
        "open_interest",
        "implied_volatility",
    ]
    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["expiration"] = pd.to_datetime(data["expiration"], errors="coerce")
    data["mid_price"] = 0.5 * (data["bid"] + data["ask"])
    data["maturity"] = (data["expiration"] - data["date"]).dt.days / trading_days_per_year

    data = data.dropna(subset=["date", "expiration", "strike", "mid_price", "maturity"])
    data = data[data["ask"] >= data["bid"]]
    data = data[data["mid_price"] > 0.0]
    data = data[data["maturity"] > 0.0]
    return data.reset_index(drop=True)


def summarize_option_data(frame: pd.DataFrame) -> dict[str, object]:
    """Return a short summary used in notebook 1."""
    return {
        "row_count": int(len(frame)),
        "column_count": int(len(frame.columns)),
        "columns": list(frame.columns),
        "date_min": frame["date"].min() if "date" in frame else None,
        "date_max": frame["date"].max() if "date" in frame else None,
        "expiration_min": frame["expiration"].min() if "expiration" in frame else None,
        "expiration_max": frame["expiration"].max() if "expiration" in frame else None,
    }
