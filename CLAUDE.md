# Quant Research

## Project Overview

Quantitative finance toolkit based on "A Practical Guide To Quantitative Finance Interviews" (Green Book by Xinfeng Zhou). Provides 1 unified Claude Code agent and 8 executable skills covering brain teasers, calculus, linear algebra, probability, stochastic processes, derivatives pricing, and numerical methods.

## Agent

- `@quant-finance-master` — Unified entry point for all quantitative finance tasks. Routes to appropriate skills automatically.

## Skills

| Skill | Slash Command | Purpose |
|-------|---------------|---------|
| probability-solver | `/probability-solver` | Combinatorics, Bayes, distributions, Monte Carlo simulation |
| monte-carlo-pricer | `/monte-carlo-pricer` | European/Asian/Barrier/Lookback option MC pricing |
| stochastic-simulator | `/stochastic-simulator` | BM, GBM, Markov chains, random walks, OU process |
| linear-algebra-toolkit | `/linear-algebra-toolkit` | QR/LU/Cholesky decomposition, eigenvalues, SVD |
| numerical-methods | `/numerical-methods` | Newton's method, FDM for BSM PDE, implied volatility |
| greeks-dashboard | `/greeks-dashboard` | Delta/Gamma/Theta/Vega/Rho, put-call parity |
| dynamic-programming-solver | `/dynamic-programming-solver` | Gambler's ruin, binomial tree, optimal stopping |
| quant-interview-drill | `/quant-interview-drill` | 60 practice problems from Green Book |

## Dependencies

- Python 3.8+
- `numpy`, `scipy`, `sympy`, `pyyaml`

## Quick Verification

```bash
make verify
```
