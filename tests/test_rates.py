import pandas as pd

from heston_project.data.rates import select_monthly_rate


def test_select_monthly_rate_returns_matching_month() -> None:
    rates = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-11-01", "2024-12-01"]),
            "rate": [0.04291, 0.04148],
        }
    )
    rate = select_monthly_rate(rates, pd.Timestamp("2024-12-31"))
    assert abs(rate - 0.04148) < 1e-12
