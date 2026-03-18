# Implied Volatility Surface Report

## Objective

The objective is to reconstruct a call implied-volatility surface from SPY option market data using Black-Scholes inversion.

The workflow implemented in the repository is:

1. start from market quotes
2. build a market call price from bid and ask
3. compute time to maturity
4. estimate the underlying spot level for the observation date
5. invert Black-Scholes with Newton-Raphson
6. organize the implied volatilities by strike, maturity, and moneyness
7. plot the surface and a smile slice

## Data And Inputs

### Options data

Raw options data is stored in:

- [data/raw/sp500](/Users/axel.chapignac/Desktop/Heston%20Model%20-%20TER/data/raw/sp500)

Each observation contains at least:

- `date`
- `expiration`
- `strike`
- `type`
- `bid`
- `ask`
- `mark`
- `volume`
- `open_interest`

### Risk-free rate

The risk-free proxy is the monthly U.S. 1-year bond yield stored in:

- [us_1y_bond_yield_2024_monthly.csv](/Users/axel.chapignac/Desktop/Heston%20Model%20-%20TER/data/raw/rates/us_1y_bond_yield_2024_monthly.csv)

The file contains the documentation source directly in the `source` column:

- `https://fr.investing.com/rates-bonds/u.s.-1-year-bond-yield-historical-data`

For the current surface, the observation date is December 31, 2024, so the selected monthly rate is the December 2024 value:

- `r = 4.148% = 0.04148`

## Formulas Used

### Market call price

The market call price used for inversion is the mid quote:

```text
C_market = (bid + ask) / 2
```

### Maturity

Time to maturity is computed with 252 trading days:

```text
T = (expiration - t0) / 252
```

where:

- `t0` is the observation date
- `expiration` is the option maturity date

### Black-Scholes call price

The Black-Scholes call price is:

```text
C_BS = S N(d1) - K e^{-rT} N(d2)
```

with:

```text
d1 = [ln(S / K) + (r + 0.5 sigma^2) T] / (sigma sqrt(T))
d2 = d1 - sigma sqrt(T)
```

### Vega

Newton-Raphson requires the derivative of the price with respect to volatility:

```text
Vega = S sqrt(T) phi(d1)
```

where `phi` is the standard normal density.

## Newton-Raphson Algorithm

The implied volatility is defined as the value of `sigma` such that:

```text
C_BS(sigma) = C_market
```

The Newton-Raphson iteration used in [solver.py](/Users/axel.chapignac/Desktop/Heston%20Model%20-%20TER/src/heston_project/implied_vol/solver.py) is:

```text
sigma_{n+1} = sigma_n - [C_BS(sigma_n) - C_market] / Vega(sigma_n)
```

Implementation choices:

- a positive initial guess is used
- the option price is checked against Black-Scholes no-arbitrage bounds
- the algorithm stops when the pricing error is below a tolerance
- rows are discarded when Newton-Raphson fails or when Vega is too small

## Surface Construction Method

### 1. Prepare the market dataset

Implemented in [cleaning.py](/Users/axel.chapignac/Desktop/Heston%20Model%20-%20TER/src/heston_project/data/cleaning.py):

- parse numeric columns
- parse `date` and `expiration`
- compute `mid_price`
- compute `maturity`
- keep only rows with:
  - `mid_price > 0`
  - `maturity > 0`
  - `ask >= bid`

### 2. Estimate the spot

The raw option file does not contain the underlying spot directly.

The spot is estimated from call-put parity:

```text
S = C - P + K e^{-rT}
```

For each date:

- calls and puts are matched by strike and expiration
- one spot estimate is computed per matched pair
- the daily spot retained is the median of all pairwise estimates

### 3. Keep calls and invert Black-Scholes

After the spot estimate is merged back into the option table:

- calls are selected
- moneyness is computed as:

```text
moneyness = K / S
```

- Black-Scholes is inverted for each call

### 4. Build the visual outputs

Two outputs are generated:

- a 3D implied-volatility surface in `(moneyness, maturity, implied volatility)`
- a smile for the maturity slice with the highest number of observations

The corresponding script is:

- [run_implied_vol_surface.py](/Users/axel.chapignac/Desktop/Heston%20Model%20-%20TER/scripts/run_implied_vol_surface.py)

## First Results

Current generated outputs:

- [call_iv_surface_latest.csv](/Users/axel.chapignac/Desktop/Heston%20Model%20-%20TER/data/interim/call_iv_surface_latest.csv)
- [call_iv_surface_latest.png](/Users/axel.chapignac/Desktop/Heston%20Model%20-%20TER/reports/figures/call_iv_surface_latest.png)
- [call_iv_smile_latest.png](/Users/axel.chapignac/Desktop/Heston%20Model%20-%20TER/reports/figures/call_iv_smile_latest.png)

Summary of the current reconstruction:

- observation date: `2024-12-31`
- monthly risk-free rate used: `0.04148`
- number of retained call observations: `3466`
- moneyness range: approximately `0.2573` to `1.5179`
- maturity range: approximately `0.0079` to `2.9563`
- implied volatility range: approximately `0.0642` to `3.6782`

Most populated maturity slice:

- expiration: `2025-08-15`
- maturity: `0.900794`
- number of calls: `202`

### Interpretation

The reconstructed surface already shows the expected cross-sectional geometry of equity options:

- implied volatility varies with moneyness, not only with maturity
- the smile or skew is visible once one fixes a maturity slice
- short maturities can generate very large implied volatilities for deep in-the-money or noisy quotes

The current surface is therefore usable as a first research object, but it should still be filtered further before calibration.

## Current Limitations

- the risk-free rate is monthly, not daily
- the underlying spot is estimated from parity, not observed directly
- no dividend yield is included
- no liquidity filter has been applied yet
- no spread threshold has been imposed yet
- some extreme implied volatilities remain because market quotes are noisy

## Recommended Next Steps

1. add quote-quality filters based on bid-ask spread, volume, and open interest
2. remove very extreme moneyness regions before calibration
3. compare `implied_volatility_nr` to the vendor-provided `implied_volatility`
4. smooth or interpolate the surface after filtering
5. use the cleaned surface as the calibration target for the Heston model
