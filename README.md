# Quant Research Toolkit

A comprehensive quantitative finance toolkit for interview preparation and research, built as Claude Code agents and skills. Based on *"A Practical Guide To Quantitative Finance Interviews"* (Green Book) by Xinfeng Zhou.

## Overview

This project encodes the full knowledge base of the Green Book into executable Python tools organized as 8 skills, orchestrated by a single unified agent (`@quant-finance-master`).

### Coverage (Green Book Chapters)

| Chapter | Topic | Skill(s) |
|---------|-------|----------|
| Ch.2 | Brain Teasers | `quant-interview-drill` |
| Ch.3 | Calculus & Linear Algebra | `linear-algebra-toolkit`, `numerical-methods` |
| Ch.4 | Probability Theory | `probability-solver` |
| Ch.5 | Stochastic Processes & Calculus | `stochastic-simulator`, `dynamic-programming-solver` |
| Ch.6 | Finance (Derivatives) | `greeks-dashboard`, `monte-carlo-pricer` |
| Ch.7 | Algorithms & Numerical Methods | `numerical-methods`, `monte-carlo-pricer` |

## Installation

### One-Line Install

```bash
git clone https://github.com/<your-username>/quant-research.git && cd quant-research && ./install.sh
```

### Step by Step

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/quant-research.git
cd quant-research

# 2. Run the installer (copies agents & skills to ~/.claude/)
./install.sh

# 3. Verify all 8 skills work
make verify
```

The installer will:
- Check prerequisites (Python 3.8+, numpy, scipy, sympy)
- Offer to install missing Python packages
- Copy the agent to `~/.claude/agents/`
- Copy all 8 skills to `~/.claude/skills/`

### Manual Install

If you prefer not to use the install script:

```bash
# Install Python dependencies
pip install numpy scipy sympy

# Copy agent
cp agents/quant-finance-master.md ~/.claude/agents/

# Copy all skills
cp -r skills/* ~/.claude/skills/
```

### Uninstall

```bash
./install.sh uninstall
```

### Prerequisites

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (CLI, Desktop, or IDE extension)
- Python 3.8+
- `numpy`, `scipy`, `sympy` (auto-installed by `install.sh`)

### Verify

```bash
make verify
```

## Skills

### 1. Probability Solver

Computational tool for probability problems: combinatorics, Bayes' theorem, distributions, expected value, and classic interview problems.

```bash
# Combinations
python3 skills/probability-solver/scripts/probability_solver.py combinations --n 52 --k 5

# Bayes' theorem
python3 skills/probability-solver/scripts/probability_solver.py bayes --prior 0.01 --sensitivity 0.95 --specificity 0.90

# Simulate coupon collector problem
python3 skills/probability-solver/scripts/probability_solver.py simulate --problem coupon_collector --params '{"n": 6}' --trials 100000

# Distribution query
python3 skills/probability-solver/scripts/probability_solver.py distribution --type normal --params '{"mu": 0, "sigma": 1}' --query "P(X > 1.96)"
```

### 2. Monte Carlo Pricer

Derivatives pricing via Monte Carlo simulation with variance reduction techniques.

```bash
# European call with antithetic variates
python3 skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py european \
  --S 100 --K 105 --T 1.0 --r 0.05 --sigma 0.2 --option-type call \
  --paths 100000 --antithetic

# Asian option
python3 skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py asian \
  --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 --steps 252 --paths 50000

# Barrier option (down-and-out call)
python3 skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py barrier \
  --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 --barrier 80 \
  --barrier-type down-and-out --steps 252 --paths 50000

# Convergence analysis
python3 skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py convergence \
  --S 100 --K 105 --T 1.0 --r 0.05 --sigma 0.2
```

### 3. Stochastic Simulator

Simulate stochastic processes: Brownian motion, GBM, Markov chains, random walks, Ornstein-Uhlenbeck.

```bash
# Geometric Brownian motion
python3 skills/stochastic-simulator/scripts/stochastic_sim.py gbm \
  --S0 100 --mu 0.1 --sigma 0.2 --T 1.0 --steps 252 --paths 10

# Markov chain steady state
python3 skills/stochastic-simulator/scripts/stochastic_sim.py markov \
  --transition '[[0.7,0.3],[0.4,0.6]]' --initial-state 0 --steps 10000

# Ornstein-Uhlenbeck (mean-reverting)
python3 skills/stochastic-simulator/scripts/stochastic_sim.py ou \
  --theta 1.0 --mu 0.0 --sigma 0.3 --X0 1.0 --T 5.0 --steps 1000 --paths 5

# First passage time
python3 skills/stochastic-simulator/scripts/stochastic_sim.py first-passage \
  --level 1.0 --T 10.0 --steps 10000 --paths 50000
```

### 4. Linear Algebra Toolkit

Matrix decompositions and operations for quantitative finance.

```bash
# Full matrix analysis
python3 skills/linear-algebra-toolkit/scripts/linalg_toolkit.py analyze \
  --matrix '[[4,2,1],[2,5,3],[1,3,6]]'

# Eigenvalues
python3 skills/linear-algebra-toolkit/scripts/linalg_toolkit.py eigen \
  --matrix '[[4,-2],[1,1]]'

# Cholesky decomposition
python3 skills/linear-algebra-toolkit/scripts/linalg_toolkit.py cholesky \
  --matrix '[[4,2],[2,3]]'

# Solve Ax = b
python3 skills/linear-algebra-toolkit/scripts/linalg_toolkit.py solve \
  --matrix '[[2,1],[5,3]]' --b '[4,7]'
```

### 5. Numerical Methods

Root finding, PDE solving, numerical integration, and implied volatility.

```bash
# Newton's method
python3 skills/numerical-methods/scripts/numerical_methods.py newton \
  --expr "x**3 - 2" --x0 1.0 --tol 1e-10

# Black-Scholes PDE via Crank-Nicolson
python3 skills/numerical-methods/scripts/numerical_methods.py fdm-bs \
  --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 \
  --S-max 200 --S-steps 100 --T-steps 1000 --method crank-nicolson

# Implied volatility
python3 skills/numerical-methods/scripts/numerical_methods.py implied-vol \
  --S 100 --K 105 --T 0.5 --r 0.05 --market-price 5.0 --option-type call

# Taylor series
python3 skills/numerical-methods/scripts/numerical_methods.py taylor \
  --expr "exp(x)" --x0 0 --order 10
```

### 6. Greeks Dashboard

Option Greeks calculation and sensitivity analysis.

```bash
# All Greeks for a call
python3 skills/greeks-dashboard/scripts/greeks_dashboard.py greeks \
  --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 --option-type call

# Put-call parity verification
python3 skills/greeks-dashboard/scripts/greeks_dashboard.py parity \
  --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2

# Greeks profile (vary spot)
python3 skills/greeks-dashboard/scripts/greeks_dashboard.py profile \
  --K 100 --T 1.0 --r 0.05 --sigma 0.2 --vary spot --range 70,130 --steps 30

# Portfolio Greeks
python3 skills/greeks-dashboard/scripts/greeks_dashboard.py portfolio \
  --positions '[{"S":100,"K":100,"T":0.5,"r":0.05,"sigma":0.2,"type":"call","qty":1},{"S":100,"K":110,"T":0.5,"r":0.05,"sigma":0.2,"type":"call","qty":-1}]'
```

### 7. Dynamic Programming Solver

Classic DP problems from quant interviews and binomial tree option pricing.

```bash
# Gambler's ruin
python3 skills/dynamic-programming-solver/scripts/dp_solver.py gamblers-ruin \
  --p 0.5 --initial 5 --target 10

# Optimal dice game
python3 skills/dynamic-programming-solver/scripts/dp_solver.py dice-game \
  --sides 6 --rolls 3

# Binomial tree (American put)
python3 skills/dynamic-programming-solver/scripts/dp_solver.py binomial-tree \
  --S 100 --K 105 --T 1.0 --r 0.05 --sigma 0.2 --steps 100 \
  --option-type put --exercise american

# Dynamic card game (optimal expected value)
python3 skills/dynamic-programming-solver/scripts/dp_solver.py card-game \
  --red 26 --black 26

# Secretary problem
python3 skills/dynamic-programming-solver/scripts/dp_solver.py secretary --n 100
```

### 8. Quant Interview Drill

Practice 60 curated problems from the Green Book across 6 categories.

```bash
# Random problem
python3 skills/quant-interview-drill/scripts/drill.py random

# Filter by category and difficulty
python3 skills/quant-interview-drill/scripts/drill.py random --category probability --difficulty hard

# Show hint / full solution
python3 skills/quant-interview-drill/scripts/drill.py hint --id PR-006
python3 skills/quant-interview-drill/scripts/drill.py solve --id PR-006

# List all problems in a category
python3 skills/quant-interview-drill/scripts/drill.py list --category finance

# Quiz mode
python3 skills/quant-interview-drill/scripts/drill.py quiz --count 5 --category stochastic
```

## Project Structure

```
quant-research/
├── README.md
├── CLAUDE.md                          # Claude Code project config
├── LICENSE
├── Makefile
├── requirements.txt
├── agents/
│   └── quant-finance-master.md        # Unified agent (@ in Claude Code)
└── skills/
    ├── probability-solver/
    │   ├── SKILL.md
    │   └── scripts/probability_solver.py
    ├── monte-carlo-pricer/
    │   ├── SKILL.md
    │   └── scripts/monte_carlo_pricer.py
    ├── stochastic-simulator/
    │   ├── SKILL.md
    │   └── scripts/stochastic_sim.py
    ├── linear-algebra-toolkit/
    │   ├── SKILL.md
    │   └── scripts/linalg_toolkit.py
    ├── numerical-methods/
    │   ├── SKILL.md
    │   └── scripts/numerical_methods.py
    ├── greeks-dashboard/
    │   ├── SKILL.md
    │   └── scripts/greeks_dashboard.py
    ├── dynamic-programming-solver/
    │   ├── SKILL.md
    │   └── scripts/dp_solver.py
    └── quant-interview-drill/
        ├── SKILL.md
        ├── scripts/drill.py
        └── references/problem_bank.yaml
```

## Python Packages

| Package | Purpose |
|---------|---------|
| `numpy` | Array operations, random sampling, linear algebra |
| `scipy.stats` | Probability distributions, statistical tests |
| `scipy.linalg` | Matrix decompositions (QR, LU, Cholesky, SVD) |
| `scipy.optimize` | Root finding (Newton, bisection, Brent) |
| `scipy.integrate` | Numerical integration (quad, Simpson) |
| `sympy` | Symbolic math, calculus, series expansion, ODE solving |

## Key Concepts Covered

### Mathematics
- Combinatorics, Bayes' theorem, conditional probability
- All major discrete & continuous distributions
- Taylor series, Newton's method, Lagrange multipliers
- ODEs (separable, linear, homogeneous)
- QR/LU/Cholesky decomposition, eigenvalues, SVD

### Stochastic Processes
- Markov chains (transition matrices, steady state, absorption)
- Martingales and optional stopping theorem
- Brownian motion, Ito's lemma, Feynman-Kac theorem
- Dynamic programming and optimal stopping

### Finance
- Black-Scholes-Merton PDE and formula
- Greeks (Delta, Gamma, Theta, Vega, Rho)
- Put-call parity, American vs European options
- Exotic options (Asian, Barrier, Lookback, Binary, Exchange)
- VaR, Duration/Convexity, Forward pricing
- Binomial tree pricing (CRR model)
- Monte Carlo simulation with variance reduction

### Algorithms
- Sorting, searching, dynamic programming
- Monte Carlo methods, finite difference methods
- Bit manipulation, matrix exponentiation

## Reference

Based on: Zhou, Xinfeng. *A Practical Guide To Quantitative Finance Interviews*. First Edition, 2008.

## License

MIT
