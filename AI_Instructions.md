
---
## AI Instructions for Codex — Heston Project

## Project Context

This repository is a quantitative research project focused on the implementation and analysis of the Heston stochastic volatility model in Python.

The project starts with option market data cleaning and implied volatility extraction, but the main objective is broader:

- implement Heston pricing methods
- calibrate the model to market data
- simulate stochastic variance dynamics
- analyze the practical limits of the Feller condition
- investigate risk-neutral dynamics
- study high-volatility regimes and possible extensions of the standard framework

The expected coding style is rigorous, modular, numerically stable, and research-oriented.

---

## General Coding Principles

- Use clear, explicit, and professional Python
- Prefer readability over cleverness
- Write modular code with small reusable functions
- Add docstrings to all non-trivial functions
- Use type hints when relevant
- Avoid hidden side effects
- Do not hardcode paths unless explicitly requested
- Prefer vectorized NumPy/Pandas operations where possible
- When numerical stability matters, explain the choice in comments

---

## Scientific and Numerical Standards

- Always prioritize numerical robustness
- Explicitly handle edge cases:
  - near-zero maturity
  - near-zero variance
  - very small Vega
  - invalid option quotes
  - non-convergence in root-finding
- When implementing pricing or simulation routines, include:
  - assumptions
  - formulas used
  - references when useful
- Never silently ignore numerical failures
- Raise informative exceptions or return diagnostic outputs when appropriate

---

## Preferred Project Structure

When adding code, organize it under a clean research-oriented structure such as:

```text
src/
  data/
  implied_vol/
  heston/
  calibration/
  simulation/
  utils/