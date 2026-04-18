---
name: monte-carlo-pricer
description: Monte Carlo simulation for derivatives pricing — European, Asian, Barrier, Lookback options via GBM path generation. Supports variance reduction (antithetic variates, control variates). Convergence analysis and confidence intervals. Based on Green Book Ch.7. Use when user needs MC option pricing or path-dependent derivative valuation.
---

# Monte Carlo Pricer

## Overview
Monte Carlo simulation engine for pricing derivatives. Generates GBM paths, prices path-dependent options, and provides variance reduction techniques.

## Prerequisites
- Python 3.8+ with `numpy`, `scipy`

## Usage

```bash
# European call
python3 ~/.claude/skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py european --S 100 --K 105 --T 1.0 --r 0.05 --sigma 0.2 --option-type call --paths 100000

# European put
python3 ~/.claude/skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py european --S 100 --K 95 --T 1.0 --r 0.05 --sigma 0.2 --option-type put --paths 100000

# Asian option (arithmetic average)
python3 ~/.claude/skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py asian --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 --steps 252 --paths 50000

# Barrier option (down-and-out call)
python3 ~/.claude/skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py barrier --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 --barrier 80 --barrier-type down-and-out --steps 252 --paths 50000

# Lookback option (floating strike)
python3 ~/.claude/skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py lookback --S 100 --T 1.0 --r 0.05 --sigma 0.2 --steps 252 --paths 50000

# With variance reduction
python3 ~/.claude/skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py european --S 100 --K 105 --T 1.0 --r 0.05 --sigma 0.2 --paths 100000 --antithetic --control-variate

# Convergence analysis
python3 ~/.claude/skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py convergence --S 100 --K 105 --T 1.0 --r 0.05 --sigma 0.2
```

## Variance Reduction Techniques
- **Antithetic variates**: Use -Z alongside Z to reduce variance
- **Control variates**: Use geometric Asian as control for arithmetic Asian

## Key Concepts
- GBM: dS = μSdt + σSdW → S(t) = S(0)exp((r-σ²/2)t + σW(t))
- Discounted payoff: e^(-rT) * E[payoff(S_T)]
- 95% CI: price ± 1.96 * std_error
