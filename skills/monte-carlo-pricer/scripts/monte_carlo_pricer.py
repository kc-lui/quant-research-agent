#!/usr/bin/env python3
"""
Monte Carlo Pricer — derivatives pricing via GBM path generation.
Supports European, Asian, Barrier, Lookback options with variance reduction.
Based on Green Book Ch.7.
"""

import argparse
import sys
import numpy as np
from scipy.stats import norm


# ---------------------------------------------------------------------------
# Black-Scholes analytical formulas
# ---------------------------------------------------------------------------

def bs_d1(S, K, T, r, sigma):
    return (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))


def bs_d2(S, K, T, r, sigma):
    return bs_d1(S, K, T, r, sigma) - sigma * np.sqrt(T)


def bs_call(S, K, T, r, sigma):
    d1 = bs_d1(S, K, T, r, sigma)
    d2 = bs_d2(S, K, T, r, sigma)
    return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)


def bs_put(S, K, T, r, sigma):
    d1 = bs_d1(S, K, T, r, sigma)
    d2 = bs_d2(S, K, T, r, sigma)
    return K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)


def bs_price(S, K, T, r, sigma, option_type="call"):
    if option_type == "call":
        return bs_call(S, K, T, r, sigma)
    return bs_put(S, K, T, r, sigma)


# ---------------------------------------------------------------------------
# GBM path generation
# ---------------------------------------------------------------------------

def generate_gbm_paths(S, T, r, sigma, steps, paths, antithetic=False, rng=None):
    """Generate GBM price paths. Returns array of shape (paths, steps+1)."""
    if rng is None:
        rng = np.random.default_rng()

    dt = T / steps
    nudt = (r - 0.5 * sigma ** 2) * dt
    sidt = sigma * np.sqrt(dt)

    if antithetic:
        half = paths // 2
        Z = rng.standard_normal((half, steps))
        Z = np.concatenate([Z, -Z], axis=0)
        # Adjust if paths is odd
        if paths % 2 == 1:
            Z = np.concatenate([Z, rng.standard_normal((1, steps))], axis=0)
    else:
        Z = rng.standard_normal((paths, steps))

    log_returns = nudt + sidt * Z
    log_paths = np.cumsum(log_returns, axis=1)
    log_paths = np.concatenate([np.zeros((log_returns.shape[0], 1)), log_paths], axis=1)
    price_paths = S * np.exp(log_paths)
    return price_paths


def generate_terminal_prices(S, T, r, sigma, paths, antithetic=False, rng=None):
    """Generate terminal prices S(T) directly (single step)."""
    if rng is None:
        rng = np.random.default_rng()

    if antithetic:
        half = paths // 2
        Z = rng.standard_normal(half)
        Z = np.concatenate([Z, -Z])
        if paths % 2 == 1:
            Z = np.concatenate([Z, rng.standard_normal(1)])
    else:
        Z = rng.standard_normal(paths)

    ST = S * np.exp((r - 0.5 * sigma ** 2) * T + sigma * np.sqrt(T) * Z)
    return ST


# ---------------------------------------------------------------------------
# Payoff functions
# ---------------------------------------------------------------------------

def european_payoff(ST, K, option_type="call"):
    if option_type == "call":
        return np.maximum(ST - K, 0.0)
    return np.maximum(K - ST, 0.0)


def asian_arithmetic_payoff(paths_matrix, K, option_type="call"):
    """Arithmetic average Asian option payoff."""
    avg = np.mean(paths_matrix[:, 1:], axis=1)  # exclude S(0)
    if option_type == "call":
        return np.maximum(avg - K, 0.0)
    return np.maximum(K - avg, 0.0)


def asian_geometric_payoff(paths_matrix, K, option_type="call"):
    """Geometric average Asian option payoff."""
    log_avg = np.mean(np.log(paths_matrix[:, 1:]), axis=1)
    geo_avg = np.exp(log_avg)
    if option_type == "call":
        return np.maximum(geo_avg - K, 0.0)
    return np.maximum(K - geo_avg, 0.0)


def barrier_payoff(paths_matrix, K, barrier, barrier_type, option_type="call"):
    """Barrier option payoff."""
    ST = paths_matrix[:, -1]
    path_min = np.min(paths_matrix, axis=1)
    path_max = np.max(paths_matrix, axis=1)

    if option_type == "call":
        vanilla = np.maximum(ST - K, 0.0)
    else:
        vanilla = np.maximum(K - ST, 0.0)

    if barrier_type == "down-and-out":
        alive = path_min > barrier
    elif barrier_type == "down-and-in":
        alive = path_min <= barrier
    elif barrier_type == "up-and-out":
        alive = path_max < barrier
    elif barrier_type == "up-and-in":
        alive = path_max >= barrier
    else:
        raise ValueError(f"Unknown barrier type: {barrier_type}")

    return vanilla * alive


def lookback_floating_payoff(paths_matrix, option_type="call"):
    """Floating strike lookback option payoff."""
    ST = paths_matrix[:, -1]
    if option_type == "call":
        S_min = np.min(paths_matrix, axis=1)
        return ST - S_min
    else:
        S_max = np.max(paths_matrix, axis=1)
        return S_max - ST


def lookback_fixed_payoff(paths_matrix, K, option_type="call"):
    """Fixed strike lookback option payoff."""
    if option_type == "call":
        S_max = np.max(paths_matrix, axis=1)
        return np.maximum(S_max - K, 0.0)
    else:
        S_min = np.min(paths_matrix, axis=1)
        return np.maximum(K - S_min, 0.0)


# ---------------------------------------------------------------------------
# Pricing helpers
# ---------------------------------------------------------------------------

def mc_statistics(payoffs, r, T):
    """Compute MC price, std error, and 95% CI from undiscounted payoffs."""
    discount = np.exp(-r * T)
    discounted = discount * payoffs
    price = np.mean(discounted)
    std_err = np.std(discounted, ddof=1) / np.sqrt(len(discounted))
    ci_lo = price - 1.96 * std_err
    ci_hi = price + 1.96 * std_err
    return price, std_err, ci_lo, ci_hi


def print_result(label, price, std_err, ci_lo, ci_hi, bs_analytical=None, n_paths=None):
    """Print formatted pricing result."""
    print(f"\n{'=' * 60}")
    print(f"  {label}")
    print(f"{'=' * 60}")
    if n_paths is not None:
        print(f"  Paths         : {n_paths:,}")
    print(f"  MC Price      : {price:.6f}")
    print(f"  Std Error     : {std_err:.6f}")
    print(f"  95% CI        : [{ci_lo:.6f}, {ci_hi:.6f}]")
    if bs_analytical is not None:
        print(f"  BS Analytical : {bs_analytical:.6f}")
        print(f"  Error (MC-BS) : {price - bs_analytical:+.6f}")
    print(f"{'=' * 60}\n")


# ---------------------------------------------------------------------------
# Control variate for Asian options
# ---------------------------------------------------------------------------

def asian_with_control_variate(paths_matrix, K, r, T, sigma, S0, option_type="call"):
    """
    Use geometric Asian (closed-form approx) as control variate
    for arithmetic Asian pricing.
    """
    arith_payoffs = asian_arithmetic_payoff(paths_matrix, K, option_type)
    geo_payoffs = asian_geometric_payoff(paths_matrix, K, option_type)

    # Geometric Asian closed-form approximation
    n = paths_matrix.shape[1] - 1
    sigma_g = sigma * np.sqrt((2 * n + 1) / (6 * (n + 1)))
    mu_g = (r - 0.5 * sigma ** 2) * (n + 1) / (2 * n) + 0.5 * sigma_g ** 2
    d1_g = (np.log(S0 / K) + (mu_g + 0.5 * sigma_g ** 2) * T) / (sigma_g * np.sqrt(T))
    d2_g = d1_g - sigma_g * np.sqrt(T)

    if option_type == "call":
        geo_analytical = np.exp(-r * T) * (
            S0 * np.exp(mu_g * T) * norm.cdf(d1_g) - K * norm.cdf(d2_g)
        )
    else:
        geo_analytical = np.exp(-r * T) * (
            K * norm.cdf(-d2_g) - S0 * np.exp(mu_g * T) * norm.cdf(-d1_g)
        )

    discount = np.exp(-r * T)
    disc_arith = discount * arith_payoffs
    disc_geo = discount * geo_payoffs

    # Optimal beta
    cov_matrix = np.cov(disc_arith, disc_geo)
    beta = cov_matrix[0, 1] / cov_matrix[1, 1] if cov_matrix[1, 1] > 0 else 0.0

    adjusted = disc_arith - beta * (disc_geo - geo_analytical)
    price = np.mean(adjusted)
    std_err = np.std(adjusted, ddof=1) / np.sqrt(len(adjusted))
    ci_lo = price - 1.96 * std_err
    ci_hi = price + 1.96 * std_err
    return price, std_err, ci_lo, ci_hi


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------

def cmd_european(args):
    """Price European option via MC with optional variance reduction."""
    rng = np.random.default_rng(args.seed)
    analytical = bs_price(args.S, args.K, args.T, args.r, args.sigma, args.option_type)

    if args.control_variate:
        # Control variate uses geometric average path — need full paths
        paths_matrix = generate_gbm_paths(
            args.S, args.T, args.r, args.sigma,
            steps=252, paths=args.paths,
            antithetic=args.antithetic, rng=rng,
        )
        ST = paths_matrix[:, -1]
    else:
        ST = generate_terminal_prices(
            args.S, args.T, args.r, args.sigma,
            paths=args.paths, antithetic=args.antithetic, rng=rng,
        )

    payoffs = european_payoff(ST, args.K, args.option_type)

    if args.control_variate:
        # Use BS price itself as control
        discount = np.exp(-args.r * args.T)
        disc_payoffs = discount * payoffs
        # Forward price as control
        forward = args.S * np.exp(args.r * args.T)
        beta_num = np.cov(disc_payoffs, ST)[0, 1]
        beta_den = np.var(ST)
        beta = beta_num / beta_den if beta_den > 0 else 0.0
        expected_ST = forward
        adjusted = disc_payoffs - beta * (ST - expected_ST)
        price = np.mean(adjusted)
        std_err = np.std(adjusted, ddof=1) / np.sqrt(len(adjusted))
        ci_lo = price - 1.96 * std_err
        ci_hi = price + 1.96 * std_err
    else:
        price, std_err, ci_lo, ci_hi = mc_statistics(payoffs, args.r, args.T)

    label = f"European {args.option_type.upper()} (S={args.S}, K={args.K}, T={args.T}, r={args.r}, sigma={args.sigma})"
    print_result(label, price, std_err, ci_lo, ci_hi, bs_analytical=analytical, n_paths=args.paths)


def cmd_asian(args):
    """Price arithmetic average Asian option."""
    rng = np.random.default_rng(args.seed)
    paths_matrix = generate_gbm_paths(
        args.S, args.T, args.r, args.sigma,
        steps=args.steps, paths=args.paths,
        antithetic=args.antithetic, rng=rng,
    )

    if args.control_variate:
        price, std_err, ci_lo, ci_hi = asian_with_control_variate(
            paths_matrix, args.K, args.r, args.T, args.sigma, args.S, args.option_type,
        )
    else:
        payoffs = asian_arithmetic_payoff(paths_matrix, args.K, args.option_type)
        price, std_err, ci_lo, ci_hi = mc_statistics(payoffs, args.r, args.T)

    label = (
        f"Asian Arithmetic {args.option_type.upper()} "
        f"(S={args.S}, K={args.K}, T={args.T}, r={args.r}, sigma={args.sigma}, steps={args.steps})"
    )
    vr = []
    if args.antithetic:
        vr.append("antithetic")
    if args.control_variate:
        vr.append("control-variate")
    if vr:
        label += f" [{', '.join(vr)}]"

    print_result(label, price, std_err, ci_lo, ci_hi, n_paths=args.paths)


def cmd_barrier(args):
    """Price barrier option."""
    rng = np.random.default_rng(args.seed)
    paths_matrix = generate_gbm_paths(
        args.S, args.T, args.r, args.sigma,
        steps=args.steps, paths=args.paths,
        antithetic=args.antithetic, rng=rng,
    )

    payoffs = barrier_payoff(paths_matrix, args.K, args.barrier, args.barrier_type, args.option_type)
    price, std_err, ci_lo, ci_hi = mc_statistics(payoffs, args.r, args.T)

    label = (
        f"Barrier {args.barrier_type} {args.option_type.upper()} "
        f"(S={args.S}, K={args.K}, B={args.barrier}, T={args.T}, r={args.r}, sigma={args.sigma})"
    )
    print_result(label, price, std_err, ci_lo, ci_hi, n_paths=args.paths)


def cmd_lookback(args):
    """Price lookback option."""
    rng = np.random.default_rng(args.seed)
    paths_matrix = generate_gbm_paths(
        args.S, args.T, args.r, args.sigma,
        steps=args.steps, paths=args.paths,
        antithetic=args.antithetic, rng=rng,
    )

    if args.K is not None:
        payoffs = lookback_fixed_payoff(paths_matrix, args.K, args.option_type)
        strike_label = f"Fixed Strike K={args.K}"
    else:
        payoffs = lookback_floating_payoff(paths_matrix, args.option_type)
        strike_label = "Floating Strike"

    price, std_err, ci_lo, ci_hi = mc_statistics(payoffs, args.r, args.T)

    label = (
        f"Lookback {strike_label} {args.option_type.upper()} "
        f"(S={args.S}, T={args.T}, r={args.r}, sigma={args.sigma}, steps={args.steps})"
    )
    print_result(label, price, std_err, ci_lo, ci_hi, n_paths=args.paths)


def cmd_convergence(args):
    """Run convergence analysis with increasing path counts."""
    path_counts = [1_000, 5_000, 10_000, 50_000, 100_000, 500_000]
    analytical = bs_price(args.S, args.K, args.T, args.r, args.sigma, args.option_type)

    print(f"\n{'=' * 78}")
    print(f"  Convergence Analysis: European {args.option_type.upper()}")
    print(f"  S={args.S}, K={args.K}, T={args.T}, r={args.r}, sigma={args.sigma}")
    print(f"  BS Analytical Price: {analytical:.6f}")
    print(f"{'=' * 78}")
    print(f"  {'Paths':>10s}  {'MC Price':>12s}  {'Std Error':>12s}  {'95% CI':>28s}  {'Error':>10s}")
    print(f"  {'-' * 10}  {'-' * 12}  {'-' * 12}  {'-' * 28}  {'-' * 10}")

    rng = np.random.default_rng(args.seed)

    for n in path_counts:
        ST = generate_terminal_prices(
            args.S, args.T, args.r, args.sigma,
            paths=n, antithetic=args.antithetic, rng=rng,
        )
        payoffs = european_payoff(ST, args.K, args.option_type)
        price, std_err, ci_lo, ci_hi = mc_statistics(payoffs, args.r, args.T)
        error = price - analytical
        ci_str = f"[{ci_lo:.4f}, {ci_hi:.4f}]"
        print(f"  {n:>10,d}  {price:>12.6f}  {std_err:>12.6f}  {ci_str:>28s}  {error:>+10.6f}")

    print(f"{'=' * 78}\n")


# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------

def add_common_args(parser):
    parser.add_argument("--S", type=float, required=True, help="Spot price")
    parser.add_argument("--T", type=float, required=True, help="Time to maturity (years)")
    parser.add_argument("--r", type=float, required=True, help="Risk-free rate")
    parser.add_argument("--sigma", type=float, required=True, help="Volatility")
    parser.add_argument("--paths", type=int, default=100000, help="Number of MC paths (default: 100000)")
    parser.add_argument("--antithetic", action="store_true", help="Use antithetic variates")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")


def add_strike_args(parser, required=True):
    parser.add_argument("--K", type=float, required=required, help="Strike price")


def add_option_type_args(parser):
    parser.add_argument("--option-type", choices=["call", "put"], default="call", help="Option type (default: call)")


def add_steps_args(parser):
    parser.add_argument("--steps", type=int, default=252, help="Time steps per path (default: 252)")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Monte Carlo Pricer — derivatives pricing via GBM path generation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Pricing mode")

    # European
    p_euro = subparsers.add_parser("european", help="European call/put")
    add_common_args(p_euro)
    add_strike_args(p_euro)
    add_option_type_args(p_euro)
    p_euro.add_argument("--control-variate", action="store_true", help="Use control variate (forward price)")

    # Asian
    p_asian = subparsers.add_parser("asian", help="Arithmetic average Asian option")
    add_common_args(p_asian)
    add_strike_args(p_asian)
    add_option_type_args(p_asian)
    add_steps_args(p_asian)
    p_asian.add_argument("--control-variate", action="store_true", help="Use geometric Asian as control variate")

    # Barrier
    p_barrier = subparsers.add_parser("barrier", help="Barrier option")
    add_common_args(p_barrier)
    add_strike_args(p_barrier)
    add_option_type_args(p_barrier)
    add_steps_args(p_barrier)
    p_barrier.add_argument("--barrier", type=float, required=True, help="Barrier level")
    p_barrier.add_argument(
        "--barrier-type",
        choices=["down-and-out", "down-and-in", "up-and-out", "up-and-in"],
        required=True,
        help="Barrier type",
    )

    # Lookback
    p_lookback = subparsers.add_parser("lookback", help="Lookback option")
    add_common_args(p_lookback)
    add_strike_args(p_lookback, required=False)
    add_option_type_args(p_lookback)
    add_steps_args(p_lookback)

    # Convergence
    p_conv = subparsers.add_parser("convergence", help="Convergence analysis")
    add_common_args(p_conv)
    add_strike_args(p_conv)
    add_option_type_args(p_conv)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    dispatch = {
        "european": cmd_european,
        "asian": cmd_asian,
        "barrier": cmd_barrier,
        "lookback": cmd_lookback,
        "convergence": cmd_convergence,
    }

    dispatch[args.command](args)


if __name__ == "__main__":
    main()
