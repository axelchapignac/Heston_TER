import pandas as pd

from data_cleaning import (
    flatten_option_days,
    load_latest_option_file,
    prepare_option_data,
    summarize_option_data,
)


def test_flatten_option_days_returns_dataframe() -> None:
    nested = [[{"date": "2024-01-02", "strike": 100.0}], [{"date": "2024-01-03", "strike": 105.0}]]
    frame = flatten_option_days(nested)
    assert list(frame["strike"]) == [100.0, 105.0]


def test_prepare_option_data_creates_mid_price_and_maturity() -> None:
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
    prepared = prepare_option_data(frame)
    assert prepared.iloc[0]["mid_price"] == 1.2
    assert prepared.iloc[0]["maturity"] > 0.0


def test_summarize_option_data_reports_shape() -> None:
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-02"]),
            "expiration": pd.to_datetime(["2024-02-16"]),
            "strike": [100.0],
        }
    )
    summary = summarize_option_data(frame)
    assert summary["row_count"] == 1
    assert summary["column_count"] == 3


def test_load_latest_option_file_returns_existing_file() -> None:
    path, data = load_latest_option_file()
    assert path.exists()
    assert isinstance(data, list)
