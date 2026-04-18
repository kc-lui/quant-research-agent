#!/usr/bin/env python3
"""
Greeks Dashboard — Calculate and analyze option Greeks for European options.

Subcommands:
  greeks    — All Greeks for a single European option
  parity    — Put-call parity verification
  profile   — Greeks profile table varying one parameter
  portfolio — Aggregate Greeks for a portfolio of options
"""

import argparse
import json
import math
import sys

import numpy as np
from scipy.stats import norm


# ---------------------------------------------------------------------------
# Core Black-Scholes helpers
# ---------------------------------------------------------------------------

def _d1(S: float, K: float, T: float, r: float, sigma: float, q: float) -> float:
    return (math.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))


def _d2(S: float, K: float, T: float, r: float, sigma: float, q: float) -> float:
    return _d1(S, K, T, r, sigma, q) - sigma * math.sqrt(T)


def bs_price(S: float, K: float, T: float, r: float, sigma: float, q: float,
             option_type: str) -> float:
    """Black-Scholes European option price with continuous dividend yield q."""
    d1 = _d1(S, K, T, r, sigma, q)
    d2 = _d2(S, K, T, r, sigma, q)
    if option_type == "call":
        return S * math.exp(-q * T) * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
    else:
        return K * math.exp(-r * T) * norm.cdf(-d2) - S * math.exp(-q * T) * norm.cdf(-d1)


# ---------------------------------------------------------------------------
# Greeks
# ---------------------------------------------------------------------------

def delta(S, K, T, r, sigma, q, option_type):
    d1 = _d1(S, K, T, r, sigma, q)
    if option_type == "call":
        return math.exp(-q * T) * norm.cdf(d1)
    else:
        return -math.exp(-q * T) * norm.cdf(-d1)


def gamma(S, K, T, r, sigma, q, _option_type=None):
    d1 = _d1(S, K, T, r, sigma, q)
    return math.exp(-q * T) * norm.pdf(d1) / (S * sigma * math.sqrt(T))


def theta(S, K, T, r, sigma, q, option_type):
    """Theta per year.  Divide by 365 for daily theta."""
    d1 = _d1(S, K, T, r, sigma, q)
    d2 = _d2(S, K, T, r, sigma, q)
    common = -S * math.exp(-q * T) * norm.pdf(d1) * sigma / (2 * math.sqrt(T))
    if option_type == "call":
        return common - r * K * math.exp(-r * T) * norm.cdf(d2) + q * S * math.exp(-q * T) * norm.cdf(d1)
    else:
        return common + r * K * math.exp(-r * T) * norm.cdf(-d2) - q * S * math.exp(-q * T) * norm.cdf(-d1)


def vega(S, K, T, r, sigma, q, _option_type=None):
    d1 = _d1(S, K, T, r, sigma, q)
    return S * math.exp(-q * T) * norm.pdf(d1) * math.sqrt(T)


def rho(S, K, T, r, sigma, q, option_type):
    d2 = _d2(S, K, T, r, sigma, q)
    if option_type == "call":
        return K * T * math.exp(-r * T) * norm.cdf(d2)
    else:
        return -K * T * math.exp(-r * T) * norm.cdf(-d2)


def compute_all_greeks(S, K, T, r, sigma, q, option_type):
    """Return dict with price, intrinsic, time value, and all Greeks."""
    price = bs_price(S, K, T, r, sigma, q, option_type)
    if option_type == "call":
        intrinsic = max(S - K, 0.0)
    else:
        intrinsic = max(K - S, 0.0)
    return {
        "price": price,
        "intrinsic": intrinsic,
        "time_value": price - intrinsic,
        "delta": delta(S, K, T, r, sigma, q, option_type),
        "gamma": gamma(S, K, T, r, sigma, q),
        "theta": theta(S, K, T, r, sigma, q, option_type),
        "theta_daily": theta(S, K, T, r, sigma, q, option_type) / 365.0,
        "vega": vega(S, K, T, r, sigma, q),
        "rho": rho(S, K, T, r, sigma, q, option_type),
    }


# ---------------------------------------------------------------------------
# Subcommand: greeks
# ---------------------------------------------------------------------------

def cmd_greeks(args):
    g = compute_all_greeks(args.S, args.K, args.T, args.r, args.sigma, args.q, args.option_type)
    print(f"\n{'='*50}")
    print(f"  European {args.option_type.upper()} Option Greeks")
    print(f"{'='*50}")
    print(f"  S = {args.S:<10}  K = {args.K:<10}  T = {args.T}")
    print(f"  r = {args.r:<10}  sigma = {args.sigma:<6}  q = {args.q}")
    print(f"{'='*50}")
    print(f"  BS Price       : {g['price']:>12.6f}")
    print(f"  Intrinsic      : {g['intrinsic']:>12.6f}")
    print(f"  Time Value     : {g['time_value']:>12.6f}")
    print(f"{'─'*50}")
    print(f"  Delta          : {g['delta']:>12.6f}")
    print(f"  Gamma          : {g['gamma']:>12.6f}")
    print(f"  Theta (annual) : {g['theta']:>12.6f}")
    print(f"  Theta (daily)  : {g['theta_daily']:>12.6f}")
    print(f"  Vega           : {g['vega']:>12.6f}")
    print(f"  Rho            : {g['rho']:>12.6f}")
    print(f"{'='*50}\n")


# ---------------------------------------------------------------------------
# Subcommand: parity
# ---------------------------------------------------------------------------

def cmd_parity(args):
    S, K, T, r, sigma, q = args.S, args.K, args.T, args.r, args.sigma, args.q
    call_price = bs_price(S, K, T, r, sigma, q, "call")
    put_price = bs_price(S, K, T, r, sigma, q, "put")
    lhs = call_price - put_price
    rhs = S * math.exp(-q * T) - K * math.exp(-r * T)
    discrepancy = lhs - rhs

    print(f"\n{'='*50}")
    print(f"  Put-Call Parity Verification")
    print(f"{'='*50}")
    print(f"  S = {S:<10}  K = {K:<10}  T = {T}")
    print(f"  r = {r:<10}  sigma = {sigma:<6}  q = {q}")
    print(f"{'─'*50}")
    print(f"  Call Price (C)          : {call_price:>12.6f}")
    print(f"  Put  Price (P)          : {put_price:>12.6f}")
    print(f"{'─'*50}")
    print(f"  C - P                   : {lhs:>12.6f}")
    print(f"  S*e^(-qT) - K*e^(-rT)  : {rhs:>12.6f}")
    print(f"  Discrepancy             : {discrepancy:>12.2e}")
    status = "PASS" if abs(discrepancy) < 1e-8 else "FAIL"
    print(f"  Status                  : {status}")
    print(f"{'='*50}\n")


# ---------------------------------------------------------------------------
# Subcommand: profile
# ---------------------------------------------------------------------------

def cmd_profile(args):
    lo, hi = [float(x) for x in args.range.split(",")]
    values = np.linspace(lo, hi, args.steps)

    # Defaults when a parameter is the varying axis
    S = getattr(args, "S", 100.0) or 100.0
    K = getattr(args, "K", 100.0) or 100.0
    T = getattr(args, "T", 1.0) or 1.0
    r = getattr(args, "r", 0.05) or 0.05
    sigma = getattr(args, "sigma", 0.2) or 0.2
    q = getattr(args, "q", 0.0) or 0.0

    header_map = {"spot": "Spot", "time": "T", "sigma": "Sigma", "strike": "Strike"}
    vary_label = header_map.get(args.vary, args.vary)

    # Table header
    hdr = (f"{'':>2} {vary_label:>8}  "
           f"{'C_Delta':>8} {'P_Delta':>8}  "
           f"{'Gamma':>8}  "
           f"{'C_Theta':>8} {'P_Theta':>8}  "
           f"{'Vega':>8}")
    print(f"\n{'='*len(hdr)}")
    print(f"  Greeks Profile — vary {args.vary}")
    params = []
    if args.vary != "spot":
        params.append(f"S={S}")
    if args.vary != "strike":
        params.append(f"K={K}")
    if args.vary != "time":
        params.append(f"T={T}")
    params += [f"r={r}", f"q={q}"]
    if args.vary != "sigma":
        params.append(f"sigma={sigma}")
    print(f"  Fixed: {', '.join(params)}")
    print(f"{'='*len(hdr)}")
    print(hdr)
    print(f"{'─'*len(hdr)}")

    for v in values:
        s, k, t, sg = S, K, T, sigma
        if args.vary == "spot":
            s = v
        elif args.vary == "time":
            t = v
        elif args.vary == "sigma":
            sg = v
        elif args.vary == "strike":
            k = v

        cd = delta(s, k, t, r, sg, q, "call")
        pd_ = delta(s, k, t, r, sg, q, "put")
        g = gamma(s, k, t, r, sg, q)
        ct = theta(s, k, t, r, sg, q, "call") / 365.0
        pt = theta(s, k, t, r, sg, q, "put") / 365.0
        ve = vega(s, k, t, r, sg, q)

        print(f"   {v:>8.3f}  "
              f"{cd:>8.4f} {pd_:>8.4f}  "
              f"{g:>8.6f}  "
              f"{ct:>8.4f} {pt:>8.4f}  "
              f"{ve:>8.4f}")

    print(f"{'='*len(hdr)}\n")


# ---------------------------------------------------------------------------
# Subcommand: portfolio
# ---------------------------------------------------------------------------

def cmd_portfolio(args):
    positions = json.loads(args.positions)
    agg = {"delta": 0.0, "gamma": 0.0, "theta": 0.0, "vega": 0.0, "rho": 0.0, "value": 0.0}

    print(f"\n{'='*80}")
    print(f"  Portfolio Greeks")
    print(f"{'='*80}")
    fmt = (f"  {'#':>2} {'Type':>5} {'Qty':>5} {'S':>7} {'K':>7} {'T':>6} "
           f"{'Price':>8} {'Delta':>8} {'Gamma':>8} {'Theta/d':>8} {'Vega':>8} {'Rho':>8}")
    print(fmt)
    print(f"  {'─'*78}")

    for i, pos in enumerate(positions, 1):
        otype = pos.get("type", "call")
        qty = pos.get("qty", 1)
        S = pos["S"]
        K = pos["K"]
        T = pos["T"]
        r = pos.get("r", 0.05)
        sig = pos.get("sigma", 0.2)
        q = pos.get("q", 0.0)

        g = compute_all_greeks(S, K, T, r, sig, q, otype)

        print(f"  {i:>2} {otype:>5} {qty:>5} {S:>7.2f} {K:>7.2f} {T:>6.2f} "
              f"{g['price']:>8.4f} {g['delta']:>8.4f} {g['gamma']:>8.6f} "
              f"{g['theta_daily']:>8.4f} {g['vega']:>8.4f} {g['rho']:>8.4f}")

        agg["value"] += qty * g["price"]
        agg["delta"] += qty * g["delta"]
        agg["gamma"] += qty * g["gamma"]
        agg["theta"] += qty * g["theta_daily"]
        agg["vega"] += qty * g["vega"]
        agg["rho"] += qty * g["rho"]

    print(f"  {'─'*78}")
    print(f"  {'AGG':>8} {'':>13} {'':>14} "
          f"{agg['value']:>8.4f} {agg['delta']:>8.4f} {agg['gamma']:>8.6f} "
          f"{agg['theta']:>8.4f} {agg['vega']:>8.4f} {agg['rho']:>8.4f}")
    print(f"{'='*80}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Greeks Dashboard — European option Greeks calculator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # --- greeks ---
    p_greeks = sub.add_parser("greeks", help="Calculate all Greeks for a single option")
    for p in [p_greeks]:
        p.add_argument("--S", type=float, required=True, help="Spot price")
        p.add_argument("--K", type=float, required=True, help="Strike price")
        p.add_argument("--T", type=float, required=True, help="Time to expiry (years)")
        p.add_argument("--r", type=float, required=True, help="Risk-free rate")
        p.add_argument("--sigma", type=float, required=True, help="Volatility")
        p.add_argument("--q", type=float, default=0.0, help="Continuous dividend yield")
        p.add_argument("--option-type", choices=["call", "put"], default="call")
    p_greeks.set_defaults(func=cmd_greeks)

    # --- parity ---
    p_parity = sub.add_parser("parity", help="Verify put-call parity")
    p_parity.add_argument("--S", type=float, required=True)
    p_parity.add_argument("--K", type=float, required=True)
    p_parity.add_argument("--T", type=float, required=True)
    p_parity.add_argument("--r", type=float, required=True)
    p_parity.add_argument("--sigma", type=float, required=True)
    p_parity.add_argument("--q", type=float, default=0.0)
    p_parity.set_defaults(func=cmd_parity)

    # --- profile ---
    p_profile = sub.add_parser("profile", help="Greeks profile varying one parameter")
    p_profile.add_argument("--S", type=float, default=None, help="Spot price")
    p_profile.add_argument("--K", type=float, default=None, help="Strike price")
    p_profile.add_argument("--T", type=float, default=None, help="Time to expiry")
    p_profile.add_argument("--r", type=float, default=0.05, help="Risk-free rate")
    p_profile.add_argument("--sigma", type=float, default=None, help="Volatility")
    p_profile.add_argument("--q", type=float, default=0.0, help="Dividend yield")
    p_profile.add_argument("--vary", required=True, choices=["spot", "time", "sigma", "strike"],
                           help="Parameter to vary")
    p_profile.add_argument("--range", required=True, help="lo,hi  e.g. 70,130")
    p_profile.add_argument("--steps", type=int, default=20, help="Number of steps")
    p_profile.set_defaults(func=cmd_profile)

    # --- portfolio ---
    p_port = sub.add_parser("portfolio", help="Aggregate Greeks for a portfolio")
    p_port.add_argument("--positions", required=True,
                        help='JSON array of positions, e.g. \'[{"S":100,"K":100,"T":0.5,"r":0.05,"sigma":0.2,"type":"call","qty":1}]\'')
    p_port.set_defaults(func=cmd_portfolio)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
