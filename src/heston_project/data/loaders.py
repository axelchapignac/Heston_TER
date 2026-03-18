"""Load raw market datasets used in the project."""

import json
from pathlib import Path

import pandas as pd

from heston_project.config import RAW_RATES_DIR, RAW_SP500_DIR


def load_json(path: Path) -> list:
    """Return the decoded JSON payload stored at ``path``."""
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def list_sp500_option_files(directory: Path = RAW_SP500_DIR) -> list[Path]:
    """Return the sorted list of SP500 raw option files."""
    return sorted(directory.glob("spy_options_data_*.json"))


def load_sp500_option_file(file_index: int = -1, directory: Path = RAW_SP500_DIR) -> tuple[Path, list]:
    """Load one SP500 option file by sorted index, defaulting to the latest one."""
    files = list_sp500_option_files(directory=directory)
    if not files:
        raise FileNotFoundError(f"No option files found in {directory}.")

    selected = files[file_index]
    return selected, load_json(selected)


def load_us_1y_rate_history(
    path: Path = RAW_RATES_DIR / "us_1y_bond_yield_2024_monthly.csv",
) -> pd.DataFrame:
    """Load the monthly U.S. 1-year bond yield history used as risk-free proxy."""
    rates = pd.read_csv(path, parse_dates=["date"])
    rates["yield_percent"] = pd.to_numeric(rates["yield_percent"], errors="coerce")
    rates["rate"] = rates["yield_percent"] / 100.0
    return rates
