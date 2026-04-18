---
name: dynamic-programming-solver
description: Dynamic programming for quantitative finance — gambler's ruin, optimal stopping, dice games, World Series pricing, binomial tree option pricing, coin games, card games. Based on Green Book Ch.5.3. Use when user needs DP solutions for sequential decision problems or binomial tree pricing.
---

# Dynamic Programming Solver

## Overview
Solves sequential decision and pricing problems using dynamic programming. Covers classic quant interview problems and binomial tree option pricing.

## Prerequisites
- Python 3.8+ with `numpy`

## Usage

```bash
# Gambler's ruin
python3 ~/.claude/skills/dynamic-programming-solver/scripts/dp_solver.py gamblers-ruin --p 0.5 --initial 5 --target 10

# Dice game (expected payoff of rolling dice with option to stop)
python3 ~/.claude/skills/dynamic-programming-solver/scripts/dp_solver.py dice-game --sides 6 --rolls 3

# World Series (probability team A wins best-of-7)
python3 ~/.claude/skills/dynamic-programming-solver/scripts/dp_solver.py world-series --p 0.6 --wins-needed 4

# Binomial tree option pricing
python3 ~/.claude/skills/dynamic-programming-solver/scripts/dp_solver.py binomial-tree --S 100 --K 105 --T 1.0 --r 0.05 --sigma 0.2 --steps 100 --option-type call --exercise american

# Optimal stopping (secretary problem / best choice)
python3 ~/.claude/skills/dynamic-programming-solver/scripts/dp_solver.py secretary --n 100

# Coin game (two players pick from ends of array)
python3 ~/.claude/skills/dynamic-programming-solver/scripts/dp_solver.py coin-game --values '[3,9,1,2]'

# Dynamic card game (expected value of drawing from shuffled deck)
python3 ~/.claude/skills/dynamic-programming-solver/scripts/dp_solver.py card-game --red 26 --black 26
```

## Key Concepts
- **Bellman equation**: V(state) = max/min over actions of [reward + V(next_state)]
- **Gambler's ruin**: P(reach N | start at k) with win prob p per round
- **Binomial tree**: u = e^{sigma*sqrt(dt)}, d = 1/u, p = (e^{r*dt}-d)/(u-d)
- **Optimal stopping**: Stop when current value >= expected value of continuing
