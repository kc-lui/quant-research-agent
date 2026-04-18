#!/usr/bin/env python3
"""Numerical methods for quantitative finance.

Subcommands:
  newton       -- Newton's method for root finding
  bisection    -- Bisection method for root finding
  fdm-bs       -- Finite difference method for Black-Scholes PDE
  integrate    -- Numerical integration (Simpson, trapezoid, Gauss)
  taylor       -- Taylor series expansion
  implied-vol  -- Implied volatility via Newton's method on BS formula
"""

import argparse
import math
import sys

import numpy as np
import sympy as sp
from scipy import integrate as sci_integrate
from scipy.stats import norm


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_expr(expr_str: str, var: str = "x") -> sp.Expr:
    """Parse a string expression into a sympy expression."""
    x = sp.Symbol(var)
    local_dict = {var: x, "pi": sp.pi, "e": sp.E, "E": sp.E}
    return sp.sympify(expr_str, locals=local_dict)


def _lambdify(expr: sp.Expr, var: str = "x"):
    """Convert sympy expression to a callable."""
    x = sp.Symbol(var)
    return sp.lambdify(x, expr, modules=["numpy", "sympy"])


# ---------------------------------------------------------------------------
# Newton's method
# ---------------------------------------------------------------------------

def cmd_newton(args):
    x = sp.Symbol("x")
    expr = _parse_expr(args.expr)
    deriv = sp.diff(expr, x)

    f = _lambdify(expr)
    fp = _lambdify(deriv)

    print(f"f(x)  = {expr}")
    print(f"f'(x) = {deriv}")
    print(f"{'Iter':>4}  {'x_n':>22}  {'f(x_n)':>22}  {'|Δx|':>14}")
    print("-" * 70)

    xn = float(args.x0)
    for i in range(1, args.max_iter + 1):
        fxn = float(f(xn))
        fpxn = float(fp(xn))
        if abs(fpxn) < 1e-15:
            print("ERROR: derivative near zero. Aborting.")
            sys.exit(1)
        dx = fxn / fpxn
        xn_new = xn - dx
        print(f"{i:4d}  {xn_new:22.15e}  {float(f(xn_new)):22.15e}  {abs(dx):14.6e}")
        if abs(dx) < args.tol:
            print(f"\nConverged after {i} iterations.")
            print(f"Root: {xn_new:.15g}")
            return
        xn = xn_new

    print(f"\nDid not converge within {args.max_iter} iterations.")
    print(f"Last x: {xn:.15g}")


# ---------------------------------------------------------------------------
# Bisection method
# ---------------------------------------------------------------------------

def cmd_bisection(args):
    expr = _parse_expr(args.expr)
    f = _lambdify(expr)

    a, b = float(args.a), float(args.b)
    fa, fb = float(f(a)), float(f(b))

    if fa * fb > 0:
        print(f"ERROR: f(a)={fa:.6e} and f(b)={fb:.6e} have the same sign.")
        sys.exit(1)

    print(f"f(x) = {expr}")
    print(f"{'Iter':>4}  {'a':>18}  {'b':>18}  {'mid':>18}  {'f(mid)':>14}")
    print("-" * 80)

    for i in range(1, args.max_iter + 1):
        mid = (a + b) / 2.0
        fmid = float(f(mid))
        print(f"{i:4d}  {a:18.12e}  {b:18.12e}  {mid:18.12e}  {fmid:14.6e}")
        if abs(fmid) < args.tol or (b - a) / 2.0 < args.tol:
            print(f"\nConverged after {i} iterations.")
            print(f"Root: {mid:.15g}")
            return
        if fa * fmid < 0:
            b = mid
        else:
            a = mid
            fa = fmid

    print(f"\nDid not converge within {args.max_iter} iterations.")
    print(f"Last midpoint: {(a + b) / 2.0:.15g}")


# ---------------------------------------------------------------------------
# Black-Scholes analytical price
# ---------------------------------------------------------------------------

def bs_call(S, K, T, r, sigma):
    d1 = (math.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    return S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)


def bs_put(S, K, T, r, sigma):
    d1 = (math.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    return K * math.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)


def bs_vega(S, K, T, r, sigma):
    d1 = (math.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))
    return S * norm.pdf(d1) * math.sqrt(T)


# ---------------------------------------------------------------------------
# Finite Difference Method for Black-Scholes PDE
# ---------------------------------------------------------------------------

def cmd_fdm_bs(args):
    S0 = args.S
    K = args.K
    T = args.T
    r = args.r
    sigma = args.sigma
    S_max = args.S_max
    M = args.S_steps  # spatial steps
    N = args.T_steps  # time steps
    method = args.method

    dS = S_max / M
    dt = T / N
    S_grid = np.linspace(0, S_max, M + 1)

    # Option type: call
    # Terminal condition: max(S - K, 0)
    V = np.maximum(S_grid - K, 0.0)

    # Boundary conditions (European call)
    def bc_lower(t):
        return 0.0

    def bc_upper(t):
        return S_max - K * math.exp(-r * t)

    # Coefficients for interior nodes j = 1..M-1
    j = np.arange(1, M)
    aj = 0.5 * dt * (sigma**2 * j**2 - r * j)
    bj = 1.0 - dt * (sigma**2 * j**2 + r)
    cj = 0.5 * dt * (sigma**2 * j**2 + r * j)

    if method == "explicit":
        # Check stability
        lam = sigma**2 * dt / dS**2
        if lam > 0.5:
            print(f"WARNING: Explicit scheme may be unstable (lambda={lam:.4f} > 0.5).")
            print(f"  Consider increasing T-steps or decreasing S-steps.\n")

        for n in range(N - 1, -1, -1):
            t_n = n * dt
            V_new = np.zeros(M + 1)
            V_new[0] = bc_lower(t_n)
            V_new[M] = bc_upper(t_n)
            V_new[1:M] = aj * V[0:M - 1] + bj * V[1:M] + cj * V[2:M + 1]
            V = V_new

    elif method == "implicit":
        # Build tridiagonal system: A * V_new = V_old (adjusted)
        # Coefficients for implicit: rearranged
        aj_imp = -0.5 * dt * (sigma**2 * j**2 - r * j)
        bj_imp = 1.0 + dt * (sigma**2 * j**2 + r)
        cj_imp = -0.5 * dt * (sigma**2 * j**2 + r * j)

        for n in range(N - 1, -1, -1):
            t_n = n * dt
            rhs = V[1:M].copy()
            rhs[0] -= aj_imp[0] * bc_lower(t_n)
            rhs[-1] -= cj_imp[-1] * bc_upper(t_n)
            V_new = np.zeros(M + 1)
            V_new[0] = bc_lower(t_n)
            V_new[M] = bc_upper(t_n)
            V_new[1:M] = _solve_tridiagonal(aj_imp, bj_imp, cj_imp, rhs)
            V = V_new

    elif method == "crank-nicolson":
        # Average of explicit and implicit
        aj_exp = 0.25 * dt * (sigma**2 * j**2 - r * j)
        bj_exp = 1.0 - 0.5 * dt * (sigma**2 * j**2 + r)
        cj_exp = 0.25 * dt * (sigma**2 * j**2 + r * j)

        aj_imp = -0.25 * dt * (sigma**2 * j**2 - r * j)
        bj_imp = 1.0 + 0.5 * dt * (sigma**2 * j**2 + r)
        cj_imp = -0.25 * dt * (sigma**2 * j**2 + r * j)

        for n in range(N - 1, -1, -1):
            t_n = n * dt
            # Explicit part (RHS)
            rhs = aj_exp * V[0:M - 1] + bj_exp * V[1:M] + cj_exp * V[2:M + 1]
            rhs[0] -= aj_imp[0] * bc_lower(t_n)
            rhs[-1] -= cj_imp[-1] * bc_upper(t_n)
            V_new = np.zeros(M + 1)
            V_new[0] = bc_lower(t_n)
            V_new[M] = bc_upper(t_n)
            V_new[1:M] = _solve_tridiagonal(aj_imp, bj_imp, cj_imp, rhs)
            V = V_new
    else:
        print(f"ERROR: Unknown method '{method}'. Use explicit, implicit, or crank-nicolson.")
        sys.exit(1)

    # Interpolate to find price at S0
    idx = int(S0 / dS)
    if idx >= M:
        fdm_price = V[M]
    elif idx <= 0:
        fdm_price = V[0]
    else:
        # Linear interpolation
        w = (S0 - S_grid[idx]) / dS
        fdm_price = V[idx] * (1 - w) + V[idx + 1] * w

    # Analytical BS price
    analytical = bs_call(S0, K, T, r, sigma)

    print(f"FDM Method:       {method}")
    print(f"Parameters:       S={S0}, K={K}, T={T}, r={r}, sigma={sigma}")
    print(f"Grid:             S_max={S_max}, S_steps={M}, T_steps={N}")
    print(f"FDM Price:        {fdm_price:.8f}")
    print(f"Analytical BS:    {analytical:.8f}")
    print(f"Absolute Error:   {abs(fdm_price - analytical):.2e}")
    print(f"Relative Error:   {abs(fdm_price - analytical) / analytical * 100:.6f}%")


def _solve_tridiagonal(a, b, c, d):
    """Solve tridiagonal system using Thomas algorithm.

    a: lower diagonal (length n, a[0] unused conceptually but indexed from 0)
    b: main diagonal  (length n)
    c: upper diagonal (length n, c[-1] unused conceptually)
    d: right-hand side (length n)
    """
    n = len(b)
    # Make copies to avoid modifying inputs
    cp = np.zeros(n)
    dp = np.zeros(n)

    cp[0] = c[0] / b[0]
    dp[0] = d[0] / b[0]

    for i in range(1, n):
        m = a[i] / (b[i] - a[i] * cp[i - 1])
        cp[i] = c[i] / (b[i] - a[i] * cp[i - 1]) if i < n - 1 else 0.0
        dp[i] = (d[i] - a[i] * dp[i - 1]) / (b[i] - a[i] * cp[i - 1])

    x = np.zeros(n)
    x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]

    return x


# ---------------------------------------------------------------------------
# Numerical Integration
# ---------------------------------------------------------------------------

def cmd_integrate(args):
    expr = _parse_expr(args.expr)
    f = _lambdify(expr)

    a_val, b_val = float(args.a), float(args.b)
    n = args.n
    method = args.method

    if method == "simpson":
        if n % 2 != 0:
            n += 1
        h = (b_val - a_val) / n
        xs = np.linspace(a_val, b_val, n + 1)
        ys = np.array([float(f(xi)) for xi in xs])
        # Simpson's 1/3 rule
        result = ys[0] + ys[-1]
        result += 4.0 * np.sum(ys[1::2])
        result += 2.0 * np.sum(ys[2:-1:2])
        result *= h / 3.0

    elif method == "trapezoid":
        h = (b_val - a_val) / n
        xs = np.linspace(a_val, b_val, n + 1)
        ys = np.array([float(f(xi)) for xi in xs])
        result = (ys[0] + ys[-1]) / 2.0 + np.sum(ys[1:-1])
        result *= h

    elif method == "gauss":
        # Gauss-Legendre quadrature
        nodes, weights = np.polynomial.legendre.leggauss(n)
        # Transform from [-1, 1] to [a, b]
        mid = (b_val + a_val) / 2.0
        half = (b_val - a_val) / 2.0
        result = 0.0
        for node, weight in zip(nodes, weights):
            xi = mid + half * node
            result += weight * float(f(xi))
        result *= half

    else:
        print(f"ERROR: Unknown method '{method}'. Use simpson, trapezoid, or gauss.")
        sys.exit(1)

    # Compare with scipy.integrate.quad
    f_np = lambda x_val: float(f(x_val))
    quad_result, quad_error = sci_integrate.quad(f_np, a_val, b_val)

    print(f"Integrand:        {expr}")
    print(f"Interval:         [{a_val}, {b_val}]")
    print(f"Method:           {method} (n={n})")
    print(f"Result:           {result:.15g}")
    print(f"scipy.quad:       {quad_result:.15g}")
    print(f"Absolute Error:   {abs(result - quad_result):.2e}")


# ---------------------------------------------------------------------------
# Taylor Series Expansion
# ---------------------------------------------------------------------------

def cmd_taylor(args):
    x = sp.Symbol("x")
    expr = _parse_expr(args.expr)
    x0 = args.x0
    order = args.order

    series = sp.series(expr, x, x0, order + 1)
    poly = sp.Poly(series.removeO(), x)

    print(f"f(x) = {expr}")
    print(f"Expansion point:  x0 = {x0}")
    print(f"Order:            {order}")
    print(f"\nTaylor polynomial:")
    print(f"  {series}")
    print(f"\nPolynomial form:")
    print(f"  {poly.as_expr()}")

    # Remainder bound: |R_n(x)| <= |f^(n+1)(c)| / (n+1)! * |x - x0|^(n+1)
    deriv_n1 = sp.diff(expr, x, order + 1)
    print(f"\nRemainder term derivative f^({order + 1})(x):")
    print(f"  {deriv_n1}")
    print(f"\nError bound: |R_{order}(x)| <= max|f^({order + 1})(c)| / {order + 1}! * |x - {x0}|^{order + 1}")
    print(f"  where c is between x0 and x.")


# ---------------------------------------------------------------------------
# Implied Volatility
# ---------------------------------------------------------------------------

def cmd_implied_vol(args):
    S = args.S
    K = args.K
    T = args.T
    r = args.r
    market_price = args.market_price
    option_type = args.option_type
    tol = args.tol
    max_iter = args.max_iter

    if option_type == "call":
        price_fn = bs_call
    else:
        price_fn = bs_put

    # Newton's method: sigma_{n+1} = sigma_n - (BS(sigma_n) - market) / vega(sigma_n)
    sigma_n = 0.3  # initial guess

    print(f"Option type:      {option_type}")
    print(f"S={S}, K={K}, T={T}, r={r}")
    print(f"Market price:     {market_price}")
    print(f"{'Iter':>4}  {'sigma':>14}  {'BS price':>14}  {'vega':>14}  {'error':>14}")
    print("-" * 70)

    for i in range(1, max_iter + 1):
        price = price_fn(S, K, T, r, sigma_n)
        v = bs_vega(S, K, T, r, sigma_n)
        if abs(v) < 1e-15:
            print("ERROR: Vega near zero. Cannot continue.")
            sys.exit(1)
        diff = price - market_price
        sigma_new = sigma_n - diff / v
        # Clamp to positive
        sigma_new = max(sigma_new, 1e-6)
        print(f"{i:4d}  {sigma_new:14.10f}  {price:14.8f}  {v:14.8f}  {abs(diff):14.2e}")
        if abs(diff) < tol:
            print(f"\nConverged after {i} iterations.")
            print(f"Implied volatility: {sigma_new:.10f} ({sigma_new * 100:.6f}%)")
            return
        sigma_n = sigma_new

    print(f"\nDid not converge within {max_iter} iterations.")
    print(f"Last sigma: {sigma_n:.10f}")


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        description="Numerical methods for quantitative finance.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    subparsers = parser.add_subparsers(dest="command", help="Subcommand")

    # -- newton --
    p_newton = subparsers.add_parser("newton", help="Newton's method for root finding")
    p_newton.add_argument("--expr", required=True, help='Expression in x, e.g. "x**3 - 2"')
    p_newton.add_argument("--x0", type=float, required=True, help="Initial guess")
    p_newton.add_argument("--tol", type=float, default=1e-10, help="Tolerance (default 1e-10)")
    p_newton.add_argument("--max-iter", type=int, default=100, help="Max iterations (default 100)")

    # -- bisection --
    p_bisect = subparsers.add_parser("bisection", help="Bisection method for root finding")
    p_bisect.add_argument("--expr", required=True, help='Expression in x, e.g. "x**3 - 2"')
    p_bisect.add_argument("--a", type=float, required=True, help="Left bound")
    p_bisect.add_argument("--b", type=float, required=True, help="Right bound")
    p_bisect.add_argument("--tol", type=float, default=1e-10, help="Tolerance (default 1e-10)")
    p_bisect.add_argument("--max-iter", type=int, default=200, help="Max iterations (default 200)")

    # -- fdm-bs --
    p_fdm = subparsers.add_parser("fdm-bs", help="Finite difference method for BS PDE")
    p_fdm.add_argument("--S", type=float, required=True, help="Spot price")
    p_fdm.add_argument("--K", type=float, required=True, help="Strike price")
    p_fdm.add_argument("--T", type=float, required=True, help="Time to maturity")
    p_fdm.add_argument("--r", type=float, required=True, help="Risk-free rate")
    p_fdm.add_argument("--sigma", type=float, required=True, help="Volatility")
    p_fdm.add_argument("--S-max", type=float, default=200, help="Max stock price for grid")
    p_fdm.add_argument("--S-steps", type=int, default=100, help="Number of spatial steps")
    p_fdm.add_argument("--T-steps", type=int, default=1000, help="Number of time steps")
    p_fdm.add_argument("--method", choices=["explicit", "implicit", "crank-nicolson"],
                        default="crank-nicolson", help="FDM scheme")

    # -- integrate --
    p_int = subparsers.add_parser("integrate", help="Numerical integration")
    p_int.add_argument("--expr", required=True, help='Expression in x, e.g. "exp(-x**2)"')
    p_int.add_argument("--a", type=float, required=True, help="Lower bound")
    p_int.add_argument("--b", type=float, required=True, help="Upper bound")
    p_int.add_argument("--method", choices=["simpson", "trapezoid", "gauss"],
                       default="simpson", help="Integration method")
    p_int.add_argument("--n", type=int, default=1000, help="Number of points/nodes")

    # -- taylor --
    p_taylor = subparsers.add_parser("taylor", help="Taylor series expansion")
    p_taylor.add_argument("--expr", required=True, help='Expression in x, e.g. "exp(x)"')
    p_taylor.add_argument("--x0", type=float, default=0.0, help="Expansion point")
    p_taylor.add_argument("--order", type=int, default=10, help="Order of expansion")

    # -- implied-vol --
    p_iv = subparsers.add_parser("implied-vol", help="Implied volatility via Newton on BS")
    p_iv.add_argument("--S", type=float, required=True, help="Spot price")
    p_iv.add_argument("--K", type=float, required=True, help="Strike price")
    p_iv.add_argument("--T", type=float, required=True, help="Time to maturity")
    p_iv.add_argument("--r", type=float, required=True, help="Risk-free rate")
    p_iv.add_argument("--market-price", type=float, required=True, help="Observed market price")
    p_iv.add_argument("--option-type", choices=["call", "put"], default="call", help="Option type")
    p_iv.add_argument("--tol", type=float, default=1e-10, help="Tolerance")
    p_iv.add_argument("--max-iter", type=int, default=100, help="Max iterations")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    dispatch = {
        "newton": cmd_newton,
        "bisection": cmd_bisection,
        "fdm-bs": cmd_fdm_bs,
        "integrate": cmd_integrate,
        "taylor": cmd_taylor,
        "implied-vol": cmd_implied_vol,
    }

    dispatch[args.command](args)


if __name__ == "__main__":
    main()
