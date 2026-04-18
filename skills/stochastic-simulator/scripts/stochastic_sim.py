#!/usr/bin/env python3
"""Stochastic process simulator for quantitative finance.

Supports: Brownian motion, GBM, Markov chains, random walks,
first passage time, and Ornstein-Uhlenbeck processes.
"""

import argparse
import json
import sys

import numpy as np
from scipy import linalg


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _print_table(headers: list[str], rows: list[list], col_width: int = 16) -> None:
    """Print a simple aligned table."""
    fmt = "".join(f"{{:<{col_width}}}" for _ in headers)
    print(fmt.format(*headers))
    print("-" * col_width * len(headers))
    for row in rows:
        print(fmt.format(*[f"{v:.6f}" if isinstance(v, float) else str(v) for v in row]))


def _section(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


# ---------------------------------------------------------------------------
# Brownian Motion
# ---------------------------------------------------------------------------

def cmd_brownian(args: argparse.Namespace) -> None:
    """Standard Brownian motion: W(0)=0, increments ~ N(0, dt)."""
    _section("Standard Brownian Motion")
    dt = args.T / args.steps
    increments = np.random.normal(0, np.sqrt(dt), size=(args.paths, args.steps))
    paths = np.zeros((args.paths, args.steps + 1))
    paths[:, 1:] = np.cumsum(increments, axis=1)

    terminal = paths[:, -1]
    print(f"Parameters : T={args.T}, steps={args.steps}, paths={args.paths}")
    print(f"dt         : {dt:.6f}")
    print()
    _print_table(
        ["Statistic", "Value"],
        [
            ["E[W(T)]  (theory=0)", float(np.mean(terminal))],
            ["Var[W(T)] (theory=T)", float(np.var(terminal, ddof=1))],
            ["Std[W(T)]", float(np.std(terminal, ddof=1))],
            ["Min W(T)", float(np.min(terminal))],
            ["Max W(T)", float(np.max(terminal))],
        ],
    )

    if args.paths <= 20:
        print("\nSample terminal values:")
        for i, v in enumerate(terminal):
            print(f"  Path {i}: W({args.T}) = {v:.6f}")


# ---------------------------------------------------------------------------
# Geometric Brownian Motion
# ---------------------------------------------------------------------------

def cmd_gbm(args: argparse.Namespace) -> None:
    """GBM: dS = mu*S*dt + sigma*S*dW  =>  S(T) = S0*exp((mu-0.5*sigma^2)*T + sigma*W(T))."""
    _section("Geometric Brownian Motion")
    dt = args.T / args.steps
    increments = np.random.normal(0, np.sqrt(dt), size=(args.paths, args.steps))
    log_returns = (args.mu - 0.5 * args.sigma ** 2) * dt + args.sigma * increments
    log_paths = np.zeros((args.paths, args.steps + 1))
    log_paths[:, 0] = np.log(args.S0)
    log_paths[:, 1:] = np.log(args.S0) + np.cumsum(log_returns, axis=1)
    paths = np.exp(log_paths)

    terminal = paths[:, -1]
    analytical_mean = args.S0 * np.exp(args.mu * args.T)
    analytical_var = (args.S0 ** 2) * np.exp(2 * args.mu * args.T) * (np.exp(args.sigma ** 2 * args.T) - 1)

    print(f"Parameters : S0={args.S0}, mu={args.mu}, sigma={args.sigma}, T={args.T}")
    print(f"             steps={args.steps}, paths={args.paths}")
    print()
    _print_table(
        ["Statistic", "Simulated", "Analytical"],
        [
            ["E[S(T)]", float(np.mean(terminal)), float(analytical_mean)],
            ["Var[S(T)]", float(np.var(terminal, ddof=1)), float(analytical_var)],
            ["Std[S(T)]", float(np.std(terminal, ddof=1)), float(np.sqrt(analytical_var))],
        ],
        col_width=20,
    )

    pcts = np.percentile(terminal, [5, 25, 50, 75, 95])
    print("\nS(T) distribution percentiles:")
    for p, v in zip([5, 25, 50, 75, 95], pcts):
        print(f"  {p:3d}th percentile: {v:.4f}")


# ---------------------------------------------------------------------------
# Markov Chain (Steady State)
# ---------------------------------------------------------------------------

def cmd_markov(args: argparse.Namespace) -> None:
    """Simulate a discrete-time Markov chain and compute steady-state distribution."""
    _section("Markov Chain — Steady State")
    P = np.array(json.loads(args.transition), dtype=float)
    n_states = P.shape[0]

    # Validate
    row_sums = P.sum(axis=1)
    if not np.allclose(row_sums, 1.0):
        print(f"ERROR: Row sums are not 1: {row_sums}")
        sys.exit(1)

    print(f"Transition matrix ({n_states}x{n_states}):")
    for i, row in enumerate(P):
        print(f"  State {i}: [{', '.join(f'{v:.4f}' for v in row)}]")
    print(f"Initial state: {args.initial_state}, Steps: {args.steps}")

    # Simulation
    state = args.initial_state
    visit_count = np.zeros(n_states, dtype=int)
    for _ in range(args.steps):
        visit_count[state] += 1
        state = np.random.choice(n_states, p=P[state])
    visit_count[state] += 1
    empirical = visit_count / visit_count.sum()

    # Eigenvector method: left eigenvector for eigenvalue 1
    # pi * P = pi  =>  P^T * pi^T = pi^T
    eigenvalues, eigenvectors = linalg.eig(P.T)
    idx = np.argmin(np.abs(eigenvalues - 1.0))
    pi = np.real(eigenvectors[:, idx])
    pi = pi / pi.sum()

    print()
    _print_table(
        ["State", "Empirical", "Eigenvector"],
        [[f"State {i}", float(empirical[i]), float(pi[i])] for i in range(n_states)],
        col_width=16,
    )


# ---------------------------------------------------------------------------
# Markov Chain (Absorbing)
# ---------------------------------------------------------------------------

def cmd_markov_absorbing(args: argparse.Namespace) -> None:
    """Compute absorption probabilities and expected absorption times."""
    _section("Markov Chain — Absorbing States")
    P = np.array(json.loads(args.transition), dtype=float)
    n_states = P.shape[0]

    # Identify absorbing states (row is identity row)
    absorbing = [i for i in range(n_states) if np.isclose(P[i, i], 1.0) and np.isclose(P[i].sum() - P[i, i], 0.0)]
    transient = [i for i in range(n_states) if i not in absorbing]

    if not absorbing:
        print("ERROR: No absorbing states found.")
        sys.exit(1)

    print(f"States       : {list(range(n_states))}")
    print(f"Absorbing    : {absorbing}")
    print(f"Transient    : {transient}")
    print(f"Initial state: {args.initial_state}")

    if args.initial_state in absorbing:
        print(f"\nInitial state {args.initial_state} is already absorbing.")
        return

    # Extract Q (transient-to-transient) and R (transient-to-absorbing)
    Q = P[np.ix_(transient, transient)]
    R = P[np.ix_(transient, absorbing)]

    # Fundamental matrix N = (I - Q)^{-1}
    I = np.eye(len(transient))
    N = linalg.inv(I - Q)

    # Absorption probabilities: B = N * R
    B = N @ R

    # Expected absorption times: t = N * 1
    t = N @ np.ones(len(transient))

    # Map initial state to transient index
    t_idx = transient.index(args.initial_state)

    print("\nFundamental matrix N = (I - Q)^{-1}:")
    for i, row in enumerate(N):
        print(f"  Transient {transient[i]}: [{', '.join(f'{v:.4f}' for v in row)}]")

    print(f"\nFrom state {args.initial_state}:")
    print(f"  Expected steps to absorption: {t[t_idx]:.4f}")
    print()
    _print_table(
        ["Absorbing State", "Probability"],
        [[f"State {absorbing[j]}", float(B[t_idx, j])] for j in range(len(absorbing))],
    )


# ---------------------------------------------------------------------------
# Random Walk
# ---------------------------------------------------------------------------

def cmd_random_walk(args: argparse.Namespace) -> None:
    """1D random walk: +1 with prob p, -1 with prob 1-p."""
    _section("1D Random Walk")
    steps_arr = np.random.choice(
        [1, -1],
        size=(args.paths, args.steps),
        p=[args.p, 1 - args.p],
    )
    paths = np.zeros((args.paths, args.steps + 1), dtype=int)
    paths[:, 1:] = np.cumsum(steps_arr, axis=1)

    terminal = paths[:, -1]
    max_disp = np.max(np.abs(paths), axis=1)

    # Check returns to origin
    returns_to_zero = np.any(paths[:, 1:] == 0, axis=1)
    p_return = returns_to_zero.mean()

    # Theory: for symmetric walk, P(return) = 1 (recurrent in 1D)
    print(f"Parameters: p={args.p}, steps={args.steps}, paths={args.paths}")
    print()
    _print_table(
        ["Statistic", "Value"],
        [
            ["E[X(n)]", float(np.mean(terminal))],
            ["Theory E[X(n)]", float(args.steps * (2 * args.p - 1))],
            ["Var[X(n)]", float(np.var(terminal, ddof=1))],
            ["Theory Var[X(n)]", float(4 * args.p * (1 - args.p) * args.steps)],
            ["P(return to 0)", float(p_return)],
            ["E[max |X|]", float(np.mean(max_disp))],
            ["Max |X| observed", float(np.max(max_disp))],
        ],
    )


# ---------------------------------------------------------------------------
# First Passage Time
# ---------------------------------------------------------------------------

def cmd_first_passage(args: argparse.Namespace) -> None:
    """Estimate first passage time for standard BM hitting a level."""
    _section("First Passage Time — Brownian Motion")
    dt = args.T / args.steps
    t_grid = np.linspace(0, args.T, args.steps + 1)

    increments = np.random.normal(0, np.sqrt(dt), size=(args.paths, args.steps))
    paths = np.zeros((args.paths, args.steps + 1))
    paths[:, 1:] = np.cumsum(increments, axis=1)

    # Find first crossing of the level
    if args.level > 0:
        crossed = paths >= args.level
    else:
        crossed = paths <= args.level

    fpt = np.full(args.paths, np.nan)
    for i in range(args.paths):
        hits = np.where(crossed[i])[0]
        if len(hits) > 0:
            fpt[i] = t_grid[hits[0]]

    hit_mask = ~np.isnan(fpt)
    n_hit = hit_mask.sum()
    p_hit = n_hit / args.paths

    print(f"Parameters: level={args.level}, T={args.T}, steps={args.steps}, paths={args.paths}")
    print(f"dt        : {dt:.8f}")
    print()
    print(f"P(hit {args.level} by T={args.T}) = {p_hit:.4f}  ({n_hit}/{args.paths})")

    if n_hit > 0:
        fpt_hit = fpt[hit_mask]
        pcts = np.percentile(fpt_hit, [10, 25, 50, 75, 90])
        print()
        _print_table(
            ["Statistic", "Value"],
            [
                ["E[tau | hit]", float(np.mean(fpt_hit))],
                ["Std[tau | hit]", float(np.std(fpt_hit))],
                ["Min tau", float(np.min(fpt_hit))],
                ["10th pct", float(pcts[0])],
                ["25th pct", float(pcts[1])],
                ["Median tau", float(pcts[2])],
                ["75th pct", float(pcts[3])],
                ["90th pct", float(pcts[4])],
                ["Max tau", float(np.max(fpt_hit))],
            ],
        )
    print("\nNote: E[tau_a] = infinity for standard BM (theoretical).")
    print(f"      Inverse Gaussian density: f(t) = |a|/sqrt(2*pi*t^3) * exp(-a^2/(2t))")


# ---------------------------------------------------------------------------
# Ornstein-Uhlenbeck
# ---------------------------------------------------------------------------

def cmd_ou(args: argparse.Namespace) -> None:
    """OU process: dX = theta*(mu - X)*dt + sigma*dW (mean-reverting)."""
    _section("Ornstein-Uhlenbeck Process")
    dt = args.T / args.steps
    paths = np.zeros((args.paths, args.steps + 1))
    paths[:, 0] = args.X0

    noise = np.random.normal(0, np.sqrt(dt), size=(args.paths, args.steps))
    for j in range(args.steps):
        paths[:, j + 1] = (
            paths[:, j]
            + args.theta * (args.mu - paths[:, j]) * dt
            + args.sigma * noise[:, j]
        )

    terminal = paths[:, -1]

    # Analytical stationary distribution: N(mu, sigma^2 / (2*theta))
    stat_var = args.sigma ** 2 / (2 * args.theta)
    # Conditional distribution at time T given X0:
    # E[X(T)] = mu + (X0 - mu)*exp(-theta*T)
    # Var[X(T)] = sigma^2/(2*theta) * (1 - exp(-2*theta*T))
    cond_mean = args.mu + (args.X0 - args.mu) * np.exp(-args.theta * args.T)
    cond_var = (args.sigma ** 2 / (2 * args.theta)) * (1 - np.exp(-2 * args.theta * args.T))

    print(f"Parameters: theta={args.theta}, mu={args.mu}, sigma={args.sigma}")
    print(f"            X0={args.X0}, T={args.T}, steps={args.steps}, paths={args.paths}")
    print(f"Half-life : {np.log(2) / args.theta:.4f}")
    print()
    _print_table(
        ["Statistic", "Simulated", "Analytical"],
        [
            ["E[X(T)]", float(np.mean(terminal)), float(cond_mean)],
            ["Var[X(T)]", float(np.var(terminal, ddof=1)), float(cond_var)],
            ["Stationary mean", float(np.mean(terminal)), float(args.mu)],
            ["Stationary var", float(np.var(terminal, ddof=1)), float(stat_var)],
        ],
        col_width=20,
    )

    if args.paths <= 20:
        print("\nSample terminal values:")
        for i, v in enumerate(terminal):
            print(f"  Path {i}: X({args.T}) = {v:.6f}")

    print(f"\nMean-reversion: X -> {args.mu} with speed theta={args.theta}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Stochastic process simulator for quantitative finance.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # Brownian
    p = sub.add_parser("brownian", help="Standard Brownian motion")
    p.add_argument("--T", type=float, default=1.0, help="Terminal time")
    p.add_argument("--steps", type=int, default=1000, help="Number of time steps")
    p.add_argument("--paths", type=int, default=5, help="Number of sample paths")
    p.add_argument("--seed", type=int, default=None, help="Random seed")

    # GBM
    p = sub.add_parser("gbm", help="Geometric Brownian motion")
    p.add_argument("--S0", type=float, default=100.0, help="Initial price")
    p.add_argument("--mu", type=float, default=0.1, help="Drift")
    p.add_argument("--sigma", type=float, default=0.2, help="Volatility")
    p.add_argument("--T", type=float, default=1.0, help="Terminal time")
    p.add_argument("--steps", type=int, default=252, help="Number of time steps")
    p.add_argument("--paths", type=int, default=10, help="Number of sample paths")
    p.add_argument("--seed", type=int, default=None, help="Random seed")

    # Markov
    p = sub.add_parser("markov", help="Markov chain steady state")
    p.add_argument("--transition", type=str, required=True, help="Transition matrix as JSON")
    p.add_argument("--initial-state", type=int, default=0, help="Starting state index")
    p.add_argument("--steps", type=int, default=10000, help="Simulation steps")
    p.add_argument("--seed", type=int, default=None, help="Random seed")

    # Markov absorbing
    p = sub.add_parser("markov-absorbing", help="Absorbing Markov chain analysis")
    p.add_argument("--transition", type=str, required=True, help="Transition matrix as JSON")
    p.add_argument("--initial-state", type=int, default=1, help="Starting transient state")
    p.add_argument("--seed", type=int, default=None, help="Random seed")

    # Random walk
    p = sub.add_parser("random-walk", help="1D random walk")
    p.add_argument("--p", type=float, default=0.5, help="Probability of +1 step")
    p.add_argument("--steps", type=int, default=1000, help="Number of steps")
    p.add_argument("--paths", type=int, default=100, help="Number of paths")
    p.add_argument("--seed", type=int, default=None, help="Random seed")

    # First passage
    p = sub.add_parser("first-passage", help="First passage time for BM")
    p.add_argument("--level", type=float, default=1.0, help="Target level")
    p.add_argument("--T", type=float, default=10.0, help="Maximum simulation time")
    p.add_argument("--steps", type=int, default=10000, help="Number of time steps")
    p.add_argument("--paths", type=int, default=50000, help="Number of paths")
    p.add_argument("--seed", type=int, default=None, help="Random seed")

    # OU
    p = sub.add_parser("ou", help="Ornstein-Uhlenbeck process")
    p.add_argument("--theta", type=float, default=1.0, help="Mean-reversion speed")
    p.add_argument("--mu", type=float, default=0.0, help="Long-run mean")
    p.add_argument("--sigma", type=float, default=0.3, help="Volatility")
    p.add_argument("--X0", type=float, default=1.0, help="Initial value")
    p.add_argument("--T", type=float, default=5.0, help="Terminal time")
    p.add_argument("--steps", type=int, default=1000, help="Number of time steps")
    p.add_argument("--paths", type=int, default=5, help="Number of sample paths")
    p.add_argument("--seed", type=int, default=None, help="Random seed")

    return parser


COMMANDS = {
    "brownian": cmd_brownian,
    "gbm": cmd_gbm,
    "markov": cmd_markov,
    "markov-absorbing": cmd_markov_absorbing,
    "random-walk": cmd_random_walk,
    "first-passage": cmd_first_passage,
    "ou": cmd_ou,
}


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.seed is not None:
        np.random.seed(args.seed)

    COMMANDS[args.command](args)


if __name__ == "__main__":
    main()
