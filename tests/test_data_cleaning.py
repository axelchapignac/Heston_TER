import pandas as pd

from heston_project.data.cleaning import (
    estimate_spot_from_parity,
    flatten_option_days,
    prepare_option_market_frame,
    standardize_option_frame,
    summarize_option_frame,
)


def test_flatten_option_days_returns_dataframe() -> None:
    nested = [
        [{"date": "2024-01-02", "strike": 100.0}],
        [{"date": "2024-01-03", "strike": 105.0}],
    ]
    frame = flatten_option_days(nested)
    assert list(frame["strike"]) == [100.0, 105.0]


def test_standardize_option_frame_parses_dates() -> None:
    frame = pd.DataFrame({"date": ["2024-01-02"], "expiration": ["2024-02-16"]})
    cleaned = standardize_option_frame(frame)
    assert str(cleaned["date"].dtype).startswith("datetime64")
    assert str(cleaned["expiration"].dtype).startswith("datetime64")


def test_summarize_option_frame_reports_shape() -> None:
    frame = pd.DataFrame({"date": pd.to_datetime(["2024-01-02"]), "strike": [100.0]})
    summary = summarize_option_frame(frame)
    assert summary["row_count"] == 1
    assert summary["column_count"] == 2


def test_prepare_option_market_frame_creates_mid_price_and_maturity() -> None:
    frame = pd.DataFrame(
        {
            "date": ["2024-01-02"],
            "expiration": ["2024-01-12"],
            "strike": ["100"],
            "bid": ["1.0"],
            "ask": ["1.4"],
            "type": ["call"],
        }
    )
    prepared = prepare_option_market_frame(frame)
    assert prepared.iloc[0]["mid_price"] == 1.2
    assert prepared.iloc[0]["maturity"] > 0.0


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
    prepared = prepare_option_market_frame(frame)
    estimated = estimate_spot_from_parity(prepared, rate=0.0)
    assert abs(estimated.iloc[0]["spot"] - 105.0) < 1e-8
