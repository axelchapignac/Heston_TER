"""Build and visualize a Black-Scholes implied-volatility surface from market data."""

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import matplotlib
import pandas as pd

matplotlib.use("Agg")

from heston_project.data.cleaning import flatten_option_days
from heston_project.data.loaders import load_sp500_option_file, load_us_1y_rate_history
from heston_project.data.rates import select_monthly_rate
from heston_project.implied_vol.surface import build_call_iv_surface
from heston_project.utils.plotting import plot_iv_smile, plot_iv_surface, select_smile_slice


def main(observation_date: str | None = None) -> None:
    source, data = load_sp500_option_file()
    market_frame = flatten_option_days(data)
    effective_date = observation_date or max(option["date"] for day in data for option in day)
    rates = load_us_1y_rate_history()
    rate = select_monthly_rate(rates=rates, observation_date=pd.Timestamp(effective_date))
    surface = build_call_iv_surface(market_frame, rate=rate, observation_date=effective_date)

    output_path = Path("data/interim/call_iv_surface_latest.csv")
    surface.to_csv(output_path, index=False)
    print(f"Loaded raw option data from {source}.")
    print(f"Built surface for observation date {surface['date'].iloc[0].date()}.")
    print(f"Using monthly U.S. 1Y risk-free rate r = {rate:.6f}.")
    print(f"Saved call IV surface to {output_path} with {len(surface)} rows.")

    figure, _ = plot_iv_surface(surface)
    figure.savefig("reports/figures/call_iv_surface_latest.png", dpi=200, bbox_inches="tight")
    print("Saved surface figure to reports/figures/call_iv_surface_latest.png.")

    smile = select_smile_slice(surface)
    smile_figure, _ = plot_iv_smile(smile)
    smile_figure.savefig("reports/figures/call_iv_smile_latest.png", dpi=200, bbox_inches="tight")
    print(
        "Saved smile figure to reports/figures/call_iv_smile_latest.png "
        f"for expiration {smile['expiration'].iloc[0].date()}."
    )


if __name__ == "__main__":
    main()
