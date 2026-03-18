"""Plotting helpers for project figures."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.tri import Triangulation


def set_research_style() -> None:
    """Apply a simple plotting style for research charts."""
    plt.style.use("seaborn-v0_8-whitegrid")


def plot_iv_surface(surface: pd.DataFrame) -> tuple[plt.Figure, plt.Axes]:
    """Plot the implied volatility surface in moneyness-maturity space."""
    if surface.empty:
        raise ValueError("Surface is empty.")

    set_research_style()
    figure = plt.figure(figsize=(11, 7))
    axis = figure.add_subplot(111, projection="3d")
    triangulation = Triangulation(surface["moneyness"], surface["maturity"])
    trisurf = axis.plot_trisurf(
        triangulation,
        surface["implied_volatility_nr"],
        cmap="viridis",
        linewidth=0.1,
        antialiased=True,
        alpha=0.92,
    )
    axis.view_init(elev=24, azim=-128)
    axis.set_xlabel("Moneyness (K / S)")
    axis.set_ylabel("Maturity")
    axis.set_zlabel("Implied Volatility")
    axis.set_title("Call Implied Volatility Surface")
    figure.colorbar(trisurf, ax=axis, shrink=0.65, label="Implied Volatility")
    return figure, axis


def select_smile_slice(surface: pd.DataFrame) -> pd.DataFrame:
    """Return the maturity slice with the largest number of observations."""
    if surface.empty:
        raise ValueError("Surface is empty.")

    counts = (
        surface.groupby(["expiration", "maturity"], as_index=False)
        .size()
        .sort_values(["size", "maturity"], ascending=[False, True])
    )
    best = counts.iloc[0]
    smile = surface[
        (surface["expiration"] == best["expiration"]) & (surface["maturity"] == best["maturity"])
    ].copy()
    return smile.sort_values("moneyness")


def plot_iv_smile(smile: pd.DataFrame) -> tuple[plt.Figure, plt.Axes]:
    """Plot the implied-volatility smile for one maturity slice."""
    if smile.empty:
        raise ValueError("Smile slice is empty.")

    set_research_style()
    figure, axis = plt.subplots(figsize=(9, 5.5))
    axis.plot(
        smile["moneyness"],
        smile["implied_volatility_nr"],
        color="#1f4e79",
        linewidth=1.5,
    )
    axis.scatter(
        smile["moneyness"],
        smile["implied_volatility_nr"],
        color="#c44e52",
        s=18,
        alpha=0.75,
    )
    axis.set_xlabel("Moneyness (K / S)")
    axis.set_ylabel("Implied Volatility")
    axis.set_title(
        f"IV Smile | Expiration {smile['expiration'].iloc[0].date()} | "
        f"Maturity {smile['maturity'].iloc[0]:.4f}"
    )
    return figure, axis
