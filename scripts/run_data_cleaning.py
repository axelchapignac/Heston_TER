"""Entry point for raw option data cleaning."""

from heston_project.data.cleaning import (
    flatten_option_days,
    standardize_option_frame,
    summarize_option_frame,
)
from heston_project.data.loaders import load_sp500_option_file


def main() -> None:
    source, data = load_sp500_option_file()
    dataframe = flatten_option_days(data)
    dataframe = standardize_option_frame(dataframe)
    summary = summarize_option_frame(dataframe)

    print(f"Loaded {summary['row_count']} option rows from {source}.")
    print(f"Detected {summary['column_count']} columns.")
    print("Available columns:")
    for column in summary["columns"]:
        print(f"- {column}")


if __name__ == "__main__":
    main()
