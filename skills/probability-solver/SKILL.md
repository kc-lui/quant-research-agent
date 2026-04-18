---
name: probability-solver
description: Solve probability problems computationally — combinatorics (nCr, nPr), Bayes' theorem, discrete/continuous distributions, expected value, variance, covariance, order statistics, coupon collector, birthday problem. Based on Green Book Ch.4. Use when user needs probability calculations, distribution analysis, or simulation-based verification.
---

# Probability Solver

## Overview
Computational tool for probability theory problems from quantitative finance interviews. Covers combinatorics, conditional probability, Bayes' theorem, all major distributions, expected value/variance, and classic problems.

## Prerequisites
- Python 3.8+ with `numpy`, `scipy`, `sympy`

## Usage

```bash
# Combinatorics
python3 ~/.claude/skills/probability-solver/scripts/probability_solver.py combinations --n 52 --k 5

# Distribution analysis
python3 ~/.claude/skills/probability-solver/scripts/probability_solver.py distribution --type normal --params '{"mu": 0, "sigma": 1}' --query "P(X > 1.96)"

# Bayes theorem
python3 ~/.claude/skills/probability-solver/scripts/probability_solver.py bayes --prior 0.01 --sensitivity 0.95 --specificity 0.90

# Expected value via simulation
python3 ~/.claude/skills/probability-solver/scripts/probability_solver.py simulate --problem coupon_collector --params '{"n": 6}' --trials 100000

# Birthday problem
python3 ~/.claude/skills/probability-solver/scripts/probability_solver.py simulate --problem birthday --params '{"n": 23}' --trials 100000

# Order statistics
python3 ~/.claude/skills/probability-solver/scripts/probability_solver.py order_stats --distribution uniform --n 5 --k 3

# Gambler's ruin probability
python3 ~/.claude/skills/probability-solver/scripts/probability_solver.py simulate --problem gamblers_ruin --params '{"p": 0.5, "initial": 5, "target": 10}' --trials 50000
```

## Supported Distributions
- Discrete: Bernoulli, Binomial, Poisson, Geometric, Hypergeometric, Negative Binomial
- Continuous: Uniform, Normal, Exponential, Gamma, Beta, Chi-squared, Student-t, Log-normal

## Key Formulas Reference
- **Bayes**: P(A|B) = P(B|A)P(A) / P(B)
- **Combinations**: C(n,k) = n! / (k!(n-k)!)
- **Coupon Collector**: E[T] = n * H_n where H_n = sum(1/i for i=1..n)
- **Birthday**: P(match) = 1 - prod((365-i)/365 for i=0..n-1)
