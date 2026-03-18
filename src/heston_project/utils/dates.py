"""Date utilities."""

import pandas as pd


def to_timestamp(value: str) -> pd.Timestamp:
    """Convert a string to a pandas timestamp."""
    return pd.Timestamp(value)
