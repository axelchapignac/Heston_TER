# Heston Model Implementation & Volatility Regime Analysis

## Project Overview

This project focuses on the **implementation and analysis of the Heston stochastic volatility model** in Python.

The broader objective is to:

- Characterize market dynamics under stochastic volatility  
- Study the behavior of the variance process across regimes  
- Investigate the **limitations of the Feller condition**  
- Explore extensions in **high-volatility environments**  

---

## Theoretical Background

### The Heston Model

The Heston model describes the joint dynamics of the asset price and its variance :

$$
dS_t = \mu S_t dt + \sqrt{v_t} S_t dW_t^\mathbb{P}
$$

$$
dv_t = \kappa(\theta - v_t) dt + \xi \sqrt{v_t} dW_t^\mathbb{P}
$$

with:
- κ: mean reversion speed  
- θ: long-term variance  
- ξ: volatility of volatility  
- ρ: correlation between Brownian motions 

Under the **risk-neutral measure $\mathbb{Q}$**:

$$
dS_t = r S_t dt + \sqrt{v_t} S_t dW_t^\mathbb{Q}
$$

---

### The Feller Condition

The variance process remains strictly positive if:

$$
2\kappa\theta \geq \xi^2
$$

---
## Data

The dataset is too large for GitHub.

Download it here (2024 file):
https://www.kaggle.com/datasets/shankerabhigyan/s-and-p500-options-spy-implied-volatility-2019-24

Then place it in:
Data/...

## Project Objectives

### 1. Implied Volatility Construction
- Clean option chain data  
- Compute implied volatilities using Black–Scholes  
- Build volatility smiles and surfaces

### 2. Heston Model Implementation
- Characteristic function formulation 
- Semi-closed pricing formula
- Fourier-based numerical integration 

---

## Tech Stack

- Python 3.x  
- NumPy  
- Pandas  
- SciPy  
- Matplotlib  

## Workflow Layout

- `src/` contains functions, scripts and reusable logic
- `notebooks/` are lightweight analysis views built on top of `src/`
- `documentation/` describe the implemented workflow and generated artifacts

---

## Key Insight

In practice, financial markets often operate in regimes where the **Feller condition is violated**, yet the Heston model remains widely used and empirically effective.

This project aims to understand **why**, and whether a more general framework can better capture **extreme volatility behavior**.# Heston_TER
# Heston_TER
