---
name: stochastic-simulator
description: Simulate stochastic processes — Brownian motion, geometric Brownian motion, Markov chains (transition matrix, steady state, absorption), random walks, first passage time, Ornstein-Uhlenbeck process. Based on Green Book Ch.5. Use when user needs to simulate or analyze stochastic processes.
---

# Stochastic Simulator

## Overview
Simulation engine for stochastic processes covered in quantitative finance. Generates sample paths, computes statistics, and estimates key properties.

## Prerequisites
- Python 3.8+ with `numpy`, `scipy`

## Usage

```bash
# Standard Brownian motion
python3 ~/.claude/skills/stochastic-simulator/scripts/stochastic_sim.py brownian --T 1.0 --steps 1000 --paths 5

# Geometric Brownian motion
python3 ~/.claude/skills/stochastic-simulator/scripts/stochastic_sim.py gbm --S0 100 --mu 0.1 --sigma 0.2 --T 1.0 --steps 252 --paths 10

# Markov chain (steady state)
python3 ~/.claude/skills/stochastic-simulator/scripts/stochastic_sim.py markov --transition '[[0.7,0.3],[0.4,0.6]]' --initial-state 0 --steps 10000

# Markov chain (absorption probability)
python3 ~/.claude/skills/stochastic-simulator/scripts/stochastic_sim.py markov-absorbing --transition '[[1,0,0],[0.3,0.4,0.3],[0,0,1]]' --initial-state 1

# Random walk (1D symmetric)
python3 ~/.claude/skills/stochastic-simulator/scripts/stochastic_sim.py random-walk --p 0.5 --steps 1000 --paths 100

# First passage time (Brownian motion hitting level)
python3 ~/.claude/skills/stochastic-simulator/scripts/stochastic_sim.py first-passage --level 1.0 --T 10.0 --steps 10000 --paths 50000

# Ornstein-Uhlenbeck process
python3 ~/.claude/skills/stochastic-simulator/scripts/stochastic_sim.py ou --theta 1.0 --mu 0.0 --sigma 0.3 --X0 1.0 --T 5.0 --steps 1000 --paths 5
```

## Key Concepts
- **Brownian motion**: W(0)=0, independent increments, W(t)-W(s) ~ N(0,t-s)
- **GBM**: dS = μSdt + σSdW
- **Markov chain**: P(X_{n+1}|X_n,...,X_0) = P(X_{n+1}|X_n)
- **Martingale**: E[X_{n+1}|X_n,...,X_0] = X_n
- **OU process**: dX = θ(μ-X)dt + σdW (mean-reverting)
- **First passage time**: τ_a = inf{t≥0: W(t)=a}, E[τ_a] = ∞ for standard BM
