# Heston Model Implementation & Volatility Regime Analysis

## Project Overview

This project focuses on the **implementation, calibration, and analysis of the Heston stochastic volatility model** in Python.

While the computation of **implied volatility** serves as an initial step, the broader objective is to:

- Characterize market dynamics under stochastic volatility  
- Study the behavior of the variance process across regimes  
- Investigate the **limitations of the Feller condition**  
- Explore extensions in **high-volatility environments**  
- Analyze and simulate **risk-neutral dynamics**  

---

## Theoretical Background

### The Heston Model

The Heston model describes the joint dynamics of the asset price and its variance :

$$
dS_t = \mu S_t dt + \sqrt{v_t} S_t dW_t^S
$$

$$
dv_t = \kappa(\theta - v_t) dt + \xi \sqrt{v_t} dW_t^v
$$

with:
- \( \kappa \): mean reversion speed  
- \( \theta \): long-term variance  
- \( \xi \): volatility of volatility  
- \( \rho \): correlation between Brownian motions  

Under the **risk-neutral measure \( \mathbb{Q} \)**:

$$
dS_t = r S_t dt + \sqrt{v_t} S_t dW_t^S
$$

---

### The Feller Condition

The variance process remains strictly positive if:

$$
2\kappa\theta \geq \xi^2
$$

This project investigates:

- The behavior of the model when the condition is **violated**
- Whether the condition is **too restrictive in practice**
- Its relevance in **high-volatility regimes**
- Possible **extensions or relaxations**

---

## Project Objectives

### 1. Implied Volatility Construction
- Clean option chain data  
- Compute implied volatilities using Black–Scholes  
- Build volatility smiles and surfaces  

### 2. Heston Model Implementation
- Characteristic function formulation  
- Semi-closed pricing formula  
- Fourier-based numerical integration  

### 3. Model Calibration
- Calibration to market implied volatility surface  
- Stability analysis across maturities and strikes  

### 4. Numerical Simulations
- Monte Carlo simulation of Heston dynamics  
- Comparison of regimes:
  - Feller satisfied vs violated  
  - Low vs high vol-of-vol  

### 5. Feller Condition Analysis
- Identify regimes where Feller is violated  
- Study:
  - Variance hitting zero  
  - Path behavior  
  - Pricing robustness  

### 6. Risk-Neutral Dynamics
- Transition from real-world to risk-neutral measure  
- Drift adjustments  
- Consistency with observed market prices  

---

## Tech Stack

- Python 3.x  
- NumPy  
- Pandas  
- SciPy  
- Matplotlib  

---

## Expected Outputs

- Implied volatility smiles & surfaces  
- Calibrated Heston parameters  
- Simulated variance paths  
- Analysis of Feller condition violations  
- Insights on high-volatility regimes  

---

## Key Insight

In practice, financial markets often operate in regimes where the **Feller condition is violated**, yet the Heston model remains widely used and empirically effective.

This project aims to understand **why**, and whether a more general framework can better capture **extreme volatility behavior**.