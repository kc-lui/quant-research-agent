---
name: numerical-methods
description: Numerical methods for quantitative finance — Newton's method (root finding), bisection, finite difference method for BSM PDE (explicit/implicit/Crank-Nicolson), numerical integration (Simpson, Gauss quadrature), Taylor series expansion. Based on Green Book Ch.3.4 and Ch.7.3. Use for root finding, PDE solving, or numerical approximation.
---

# Numerical Methods

## Overview
Numerical computation tools for quantitative finance. Covers root finding, PDE solving (Black-Scholes via FDM), numerical integration, and series expansion.

## Prerequisites
- Python 3.8+ with `numpy`, `scipy`, `sympy`

## Usage

```bash
# Newton's method (find root of f(x) = x^3 - 2)
python3 ~/.claude/skills/numerical-methods/scripts/numerical_methods.py newton --expr "x**3 - 2" --x0 1.0 --tol 1e-10

# Bisection method
python3 ~/.claude/skills/numerical-methods/scripts/numerical_methods.py bisection --expr "x**3 - 2" --a 0 --b 2 --tol 1e-10

# Finite difference for BSM PDE (European call)
python3 ~/.claude/skills/numerical-methods/scripts/numerical_methods.py fdm-bs --S 100 --K 100 --T 1.0 --r 0.05 --sigma 0.2 --S-max 200 --S-steps 100 --T-steps 1000 --method crank-nicolson

# Numerical integration
python3 ~/.claude/skills/numerical-methods/scripts/numerical_methods.py integrate --expr "exp(-x**2)" --a 0 --b 1 --method simpson --n 1000

# Taylor series expansion
python3 ~/.claude/skills/numerical-methods/scripts/numerical_methods.py taylor --expr "exp(x)" --x0 0 --order 10

# Implied volatility (Newton's method on BS formula)
python3 ~/.claude/skills/numerical-methods/scripts/numerical_methods.py implied-vol --S 100 --K 105 --T 0.5 --r 0.05 --market-price 5.0 --option-type call
```

## Key Concepts
- **Newton**: x_{n+1} = x_n - f(x_n)/f'(x_n), quadratic convergence
- **BSM PDE**: ∂V/∂t + rS∂V/∂S + ½σ²S²∂²V/∂S² = rV
- **Crank-Nicolson**: Average of explicit and implicit, O(Δt², ΔS²)
- **Simpson's rule**: ∫f dx ≈ (h/3)[f(a) + 4f(a+h) + 2f(a+2h) + ... + f(b)]
