---
name: greeks-dashboard
description: Calculate and analyze option Greeks — Delta, Gamma, Theta, Vega, Rho for European options. Put-call parity verification, Greeks profiles across strike/spot/time, and sensitivity analysis. Based on Green Book Ch.6.2. Use when user needs Greeks calculation, option sensitivity analysis, or put-call parity checks.
---

# Greeks Dashboard

## Overview
Complete Greeks analysis tool for European options. Calculates all first and second order Greeks, verifies put-call parity, and provides sensitivity analysis.

## Prerequisites
- Python 3.8+ with `numpy`, `scipy`

## Usage

```bash
# Single option Greeks
python3 ~/.claude/skills/greeks-dashboard/scripts/greeks_dashboard.py greeks --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 --q 0 --option-type call

# Put-call parity verification
python3 ~/.claude/skills/greeks-dashboard/scripts/greeks_dashboard.py parity --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 --q 0

# Greeks profile (vary spot price)
python3 ~/.claude/skills/greeks-dashboard/scripts/greeks_dashboard.py profile --K 100 --T 1.0 --r 0.05 --sigma 0.2 --vary spot --range 70,130 --steps 30

# Greeks profile (vary time to expiry)
python3 ~/.claude/skills/greeks-dashboard/scripts/greeks_dashboard.py profile --S 100 --K 100 --r 0.05 --sigma 0.2 --vary time --range 0.01,2.0 --steps 30

# Greeks profile (vary volatility)
python3 ~/.claude/skills/greeks-dashboard/scripts/greeks_dashboard.py profile --S 100 --K 100 --T 1.0 --r 0.05 --vary sigma --range 0.05,0.80 --steps 30

# Portfolio Greeks (multiple positions)
python3 ~/.claude/skills/greeks-dashboard/scripts/greeks_dashboard.py portfolio --positions '[{"S":100,"K":100,"T":0.5,"r":0.05,"sigma":0.2,"type":"call","qty":1},{"S":100,"K":110,"T":0.5,"r":0.05,"sigma":0.2,"type":"call","qty":-1}]'
```

## Greeks Formulas (European, continuous dividend q)
- **Delta**: Call = e^{-qT}N(d1), Put = -e^{-qT}N(-d1)
- **Gamma**: e^{-qT}n(d1)/(Sσ√T) — same for call and put
- **Theta**: Call = -Se^{-qT}n(d1)σ/(2√T) - rKe^{-rT}N(d2) + qSe^{-qT}N(d1)
- **Vega**: Se^{-qT}n(d1)√T — same for call and put
- **Rho**: Call = KTe^{-rT}N(d2), Put = -KTe^{-rT}N(-d2)
- **Put-Call Parity**: C - P = Se^{-qT} - Ke^{-rT}
