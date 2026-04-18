#!/usr/bin/env python3
"""Probability Solver — computational tool for probability theory problems.

Covers combinatorics, Bayes' theorem, distributions, Monte Carlo simulation
for classic problems, and order statistics.
"""

import argparse
import json
import math
import sys
from typing import Any, Dict, Optional

import numpy as np
from scipy import stats
from scipy.special import comb, perm, factorial


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _header(title: str) -> str:
    line = "=" * 60
    return f"\n{line}\n  {title}\n{line}"


def _row(label: str, value: Any, width: int = 36) -> str:
    return f"  {label:<{width}} {value}"


# ---------------------------------------------------------------------------
# Sub-command: combinations
# ---------------------------------------------------------------------------

def cmd_combinations(args: argparse.Namespace) -> None:
    n, k = args.n, args.k
    print(_header("Combinatorics"))

    c_nk = comb(n, k, exact=True)
    p_nk = perm(n, k, exact=True)
    n_fact = math.factorial(n)

    print(_row("n", n))
    print(_row("k", k))
    print()
    print(_row("C(n, k)  [combinations]", f"{c_nk:,}"))
    print(_row("P(n, k)  [permutations]", f"{p_nk:,}"))
    print(_row("n!", f"{n_fact:,}"))

    if args.groups:
        groups = json.loads(args.groups)
        denom = 1
        for g in groups:
            denom *= math.factorial(g)
        multi = math.factorial(n) // denom
        print()
        print(_row(f"Multinomial {groups}", f"{multi:,}"))


# ---------------------------------------------------------------------------
# Sub-command: distribution
# ---------------------------------------------------------------------------

DIST_MAP = {
    # Continuous
    "uniform":      lambda p: stats.uniform(loc=p.get("a", 0), scale=p.get("b", 1) - p.get("a", 0)),
    "normal":       lambda p: stats.norm(loc=p.get("mu", 0), scale=p.get("sigma", 1)),
    "exponential":  lambda p: stats.expon(scale=1.0 / p.get("lam", 1)),
    "gamma":        lambda p: stats.gamma(a=p.get("alpha", 1), scale=1.0 / p.get("beta", 1)),
    "beta":         lambda p: stats.beta(a=p.get("alpha", 1), b=p.get("beta", 1)),
    "chi2":         lambda p: stats.chi2(df=p.get("df", 1)),
    "t":            lambda p: stats.t(df=p.get("df", 1)),
    "lognormal":    lambda p: stats.lognorm(s=p.get("sigma", 1), scale=np.exp(p.get("mu", 0))),
    # Discrete
    "bernoulli":    lambda p: stats.bernoulli(p=p.get("p", 0.5)),
    "binomial":     lambda p: stats.binom(n=p.get("n", 10), p=p.get("p", 0.5)),
    "poisson":      lambda p: stats.poisson(mu=p.get("mu", 1)),
    "geometric":    lambda p: stats.geom(p=p.get("p", 0.5)),
    "hypergeometric": lambda p: stats.hypergeom(
        M=p.get("N", 50), n=p.get("K", 10), N=p.get("n", 5)
    ),
    "negbinomial":  lambda p: stats.nbinom(n=p.get("r", 1), p=p.get("p", 0.5)),
}


def _parse_query(query: str, dist) -> None:
    """Parse simple probability queries like P(X > 1.96), P(X <= 3), P(1 < X < 5)."""
    q = query.strip()
    print()
    print(f"  Query: {q}")
    print()

    # Range query: P(a < X < b)
    for sep_left, sep_right in [("<", "<"), ("<=", "<="), ("<", "<="), ("<=", "<")]:
        pattern_variants = [
            f"P({{}}{sep_left}X{sep_right}{{}})",
            f"P({{}}{sep_left}x{sep_right}{{}})",
            f"P({{}}{sep_left} X {sep_right}{{}})",
            f"P({{}}{sep_left} x {sep_right}{{}})",
        ]
        for pv in pattern_variants:
            # Try to split
            pass

    # Simple queries
    q_inner = q
    if q_inner.startswith("P(") and q_inner.endswith(")"):
        q_inner = q_inner[2:-1].strip()

    # P(X > val), P(X >= val), P(X < val), P(X <= val), P(X = val)
    for op_str, op_func_name in [(">=", "sf_ge"), ("<=", "cdf"), (">", "sf"), ("<", "cdf_strict"), ("=", "pmf")]:
        for var in ["X", "x"]:
            token = f"{var} {op_str} "
            token_nospace = f"{var}{op_str}"
            if token in q_inner or q_inner.startswith(token_nospace):
                val_str = q_inner.split(op_str)[-1].strip()
                val = float(val_str)
                if op_func_name == "sf":
                    result = dist.sf(val)
                    print(_row(f"P(X > {val})", f"{result:.10f}"))
                elif op_func_name == "sf_ge":
                    result = 1.0 - dist.cdf(val) + (dist.pmf(val) if hasattr(dist, 'pmf') and callable(getattr(dist.dist, 'pmf', None)) else 0)
                    # For continuous: P(X >= val) = P(X > val) = sf(val)
                    result = dist.sf(val)
                    try:
                        # For discrete distributions, add back the point mass
                        pmf_val = dist.pmf(val)
                        if pmf_val > 0 and pmf_val < 1:
                            result = result + pmf_val
                    except Exception:
                        pass
                    print(_row(f"P(X >= {val})", f"{result:.10f}"))
                elif op_func_name == "cdf":
                    result = dist.cdf(val)
                    print(_row(f"P(X <= {val})", f"{result:.10f}"))
                elif op_func_name == "cdf_strict":
                    result = dist.cdf(val)
                    try:
                        pmf_val = dist.pmf(val)
                        if pmf_val > 0:
                            result = result - pmf_val
                    except Exception:
                        pass
                    print(_row(f"P(X < {val})", f"{result:.10f}"))
                elif op_func_name == "pmf":
                    try:
                        result = dist.pmf(val)
                    except AttributeError:
                        result = dist.pdf(val)
                    print(_row(f"P(X = {val}) / f({val})", f"{result:.10f}"))
                return

    # Range: a < X < b
    import re
    range_match = re.match(
        r"(-?[\d.]+)\s*([<>]=?)\s*[Xx]\s*([<>]=?)\s*(-?[\d.]+)", q_inner
    )
    if range_match:
        a = float(range_match.group(1))
        b = float(range_match.group(4))
        result = dist.cdf(b) - dist.cdf(a)
        print(_row(f"P({a} < X < {b})", f"{result:.10f}"))
        return

    print("  Could not parse query. Supported: P(X > v), P(X < v), P(X >= v), P(X <= v), P(X = v), P(a < X < b)")


def cmd_distribution(args: argparse.Namespace) -> None:
    dist_name = args.type.lower()
    if dist_name not in DIST_MAP:
        print(f"Error: Unknown distribution '{dist_name}'.")
        print(f"Supported: {', '.join(sorted(DIST_MAP.keys()))}")
        sys.exit(1)

    params = json.loads(args.params) if args.params else {}
    dist = DIST_MAP[dist_name](params)

    print(_header(f"Distribution: {dist_name}"))
    print(_row("Parameters", params))
    print()

    mean = dist.mean()
    var = dist.var()
    std = dist.std()

    print(_row("Mean (E[X])", f"{mean:.8f}"))
    print(_row("Variance (Var[X])", f"{var:.8f}"))
    print(_row("Std Dev", f"{std:.8f}"))

    try:
        median = dist.median()
        print(_row("Median", f"{median:.8f}"))
    except Exception:
        pass

    try:
        mode_val = dist.args  # not all dists expose mode easily
    except Exception:
        pass

    # Quantiles
    print()
    print("  Quantiles:")
    for q in [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99]:
        qval = dist.ppf(q)
        print(f"    {q:>6.0%}  ->  {qval:.8f}")

    if args.query:
        _parse_query(args.query, dist)


# ---------------------------------------------------------------------------
# Sub-command: bayes
# ---------------------------------------------------------------------------

def cmd_bayes(args: argparse.Namespace) -> None:
    prior = args.prior
    sens = args.sensitivity
    spec = args.specificity

    # P(Disease | Positive) = P(Pos|Disease)*P(Disease) / P(Pos)
    p_pos = sens * prior + (1 - spec) * (1 - prior)
    posterior = (sens * prior) / p_pos

    # Also compute P(Disease | Negative)
    p_neg = (1 - sens) * prior + spec * (1 - prior)
    post_neg = ((1 - sens) * prior) / p_neg

    print(_header("Bayes' Theorem"))
    print()
    print("  Given:")
    print(_row("Prior P(A)", f"{prior:.8f}"))
    print(_row("Sensitivity P(B|A)", f"{sens:.8f}"))
    print(_row("Specificity P(~B|~A)", f"{spec:.8f}"))
    print()
    print("  Derived:")
    print(_row("P(B) [total probability]", f"{p_pos:.8f}"))
    print(_row("P(A|B)  [posterior pos]", f"{posterior:.8f}"))
    print(_row("P(A|~B) [posterior neg]", f"{post_neg:.8f}"))
    print()
    print("  Interpretation:")
    print(f"    If tested positive, probability of condition: {posterior:.4%}")
    print(f"    If tested negative, probability of condition: {post_neg:.4%}")
    print(f"    Likelihood ratio (+): {sens / (1 - spec):.4f}")
    print(f"    Likelihood ratio (-): {(1 - sens) / spec:.4f}")


# ---------------------------------------------------------------------------
# Sub-command: simulate
# ---------------------------------------------------------------------------

def _sim_coupon_collector(params: Dict, trials: int) -> Dict:
    n = int(params.get("n", 6))
    rng = np.random.default_rng(42)
    steps = np.zeros(trials)
    for i in range(trials):
        collected = set()
        count = 0
        while len(collected) < n:
            collected.add(rng.integers(0, n))
            count += 1
        steps[i] = count

    analytical = n * sum(1.0 / k for k in range(1, n + 1))
    return {
        "problem": "Coupon Collector",
        "parameters": {"n_types": n},
        "simulation": {
            "trials": trials,
            "mean": float(np.mean(steps)),
            "std": float(np.std(steps)),
            "median": float(np.median(steps)),
            "min": float(np.min(steps)),
            "max": float(np.max(steps)),
        },
        "analytical": {
            "E[T]": analytical,
            "formula": f"n * H_n = {n} * H_{n} = {analytical:.6f}",
        },
    }


def _sim_birthday(params: Dict, trials: int) -> Dict:
    n = int(params.get("n", 23))
    rng = np.random.default_rng(42)
    matches = 0
    for _ in range(trials):
        bdays = rng.integers(0, 365, size=n)
        if len(set(bdays)) < n:
            matches += 1

    sim_prob = matches / trials

    # Analytical
    p_no_match = 1.0
    for i in range(n):
        p_no_match *= (365 - i) / 365.0
    analytical_prob = 1.0 - p_no_match

    return {
        "problem": "Birthday Problem",
        "parameters": {"n_people": n},
        "simulation": {
            "trials": trials,
            "P(match)": sim_prob,
        },
        "analytical": {
            "P(match)": analytical_prob,
            "formula": "1 - prod((365-i)/365 for i=0..n-1)",
        },
    }


def _sim_gamblers_ruin(params: Dict, trials: int) -> Dict:
    p = float(params.get("p", 0.5))
    initial = int(params.get("initial", 5))
    target = int(params.get("target", 10))
    rng = np.random.default_rng(42)

    wins = 0
    total_steps = []
    for _ in range(trials):
        wealth = initial
        steps = 0
        while 0 < wealth < target:
            wealth += 1 if rng.random() < p else -1
            steps += 1
        if wealth >= target:
            wins += 1
        total_steps.append(steps)

    sim_prob = wins / trials

    # Analytical (for p != 0.5 and p == 0.5)
    if abs(p - 0.5) < 1e-12:
        analytical_prob = initial / target
    else:
        q = 1 - p
        r = q / p
        analytical_prob = (1 - r ** initial) / (1 - r ** target)

    return {
        "problem": "Gambler's Ruin",
        "parameters": {"p": p, "initial": initial, "target": target},
        "simulation": {
            "trials": trials,
            "P(reach target)": sim_prob,
            "avg_steps": float(np.mean(total_steps)),
        },
        "analytical": {
            "P(reach target)": analytical_prob,
        },
    }


def _sim_dice_sum(params: Dict, trials: int) -> Dict:
    target = int(params.get("target", 20))
    sides = int(params.get("sides", 6))
    rng = np.random.default_rng(42)

    rolls_needed = np.zeros(trials)
    for i in range(trials):
        total = 0
        count = 0
        while total < target:
            total += rng.integers(1, sides + 1)
            count += 1
        rolls_needed[i] = count

    avg_roll = (sides + 1) / 2.0
    analytical_approx = target / avg_roll

    return {
        "problem": "Dice Sum",
        "parameters": {"target": target, "sides": sides},
        "simulation": {
            "trials": trials,
            "mean_rolls": float(np.mean(rolls_needed)),
            "std_rolls": float(np.std(rolls_needed)),
            "median_rolls": float(np.median(rolls_needed)),
        },
        "analytical_approx": {
            "E[rolls] ~ target / E[die]": analytical_approx,
            "note": "Approximate (exact requires renewal theory)",
        },
    }


def _sim_matching(params: Dict, trials: int) -> Dict:
    """Expected number of fixed points in a random permutation."""
    n = int(params.get("n", 10))
    rng = np.random.default_rng(42)

    fixed_points = np.zeros(trials)
    identity = np.arange(n)
    for i in range(trials):
        perm_arr = rng.permutation(n)
        fixed_points[i] = np.sum(perm_arr == identity)

    # Analytical: E[fixed points] = 1, Var = 1, for any n >= 1
    return {
        "problem": "Matching (Fixed Points)",
        "parameters": {"n": n},
        "simulation": {
            "trials": trials,
            "mean_fixed_points": float(np.mean(fixed_points)),
            "std_fixed_points": float(np.std(fixed_points)),
            "P(at_least_one)": float(np.mean(fixed_points >= 1)),
        },
        "analytical": {
            "E[fixed points]": 1.0,
            "Var[fixed points]": 1.0,
            "P(at least one) ~ 1 - 1/e": 1.0 - 1.0 / math.e,
        },
    }


SIM_PROBLEMS = {
    "coupon_collector": _sim_coupon_collector,
    "birthday": _sim_birthday,
    "gamblers_ruin": _sim_gamblers_ruin,
    "dice_sum": _sim_dice_sum,
    "matching": _sim_matching,
}


def cmd_simulate(args: argparse.Namespace) -> None:
    problem = args.problem
    if problem not in SIM_PROBLEMS:
        print(f"Error: Unknown problem '{problem}'.")
        print(f"Supported: {', '.join(sorted(SIM_PROBLEMS.keys()))}")
        sys.exit(1)

    params = json.loads(args.params) if args.params else {}
    trials = args.trials

    print(_header(f"Monte Carlo Simulation: {problem}"))
    print(_row("Trials", f"{trials:,}"))
    print()

    result = SIM_PROBLEMS[problem](params, trials)

    # Print parameters
    print("  Parameters:")
    for k, v in result.get("parameters", {}).items():
        print(f"    {k}: {v}")
    print()

    # Print simulation results
    print("  Simulation Results:")
    for k, v in result.get("simulation", {}).items():
        if k == "trials":
            continue
        if isinstance(v, float):
            print(f"    {k:<30} {v:.8f}")
        else:
            print(f"    {k:<30} {v}")
    print()

    # Print analytical results
    for section_key in ["analytical", "analytical_approx"]:
        if section_key in result:
            label = "Analytical" if section_key == "analytical" else "Analytical (approx)"
            print(f"  {label}:")
            for k, v in result[section_key].items():
                if isinstance(v, float):
                    print(f"    {k:<30} {v:.8f}")
                else:
                    print(f"    {k:<30} {v}")
            print()


# ---------------------------------------------------------------------------
# Sub-command: order_stats
# ---------------------------------------------------------------------------

ORDER_STAT_DISTS = {
    "uniform":     lambda p: stats.uniform(loc=p.get("a", 0), scale=p.get("b", 1) - p.get("a", 0)),
    "normal":      lambda p: stats.norm(loc=p.get("mu", 0), scale=p.get("sigma", 1)),
    "exponential": lambda p: stats.expon(scale=1.0 / p.get("lam", 1)),
}


def cmd_order_stats(args: argparse.Namespace) -> None:
    n = args.n
    k = args.k
    dist_name = args.distribution.lower()
    params = json.loads(args.params) if args.params else {}

    print(_header(f"Order Statistics: X_({k}) from n={n}"))

    if dist_name not in ORDER_STAT_DISTS and dist_name not in DIST_MAP:
        print(f"Error: Unknown distribution '{dist_name}'.")
        sys.exit(1)

    if dist_name in ORDER_STAT_DISTS:
        base_dist = ORDER_STAT_DISTS[dist_name](params)
    else:
        base_dist = DIST_MAP[dist_name](params)

    print(_row("Distribution", dist_name))
    print(_row("Parameters", params if params else "default"))
    print(_row("n (sample size)", n))
    print(_row("k (order statistic)", k))
    print()

    # Monte Carlo estimation
    num_sims = 500_000
    rng = np.random.default_rng(42)
    samples = base_dist.rvs(size=(num_sims, n), random_state=rng)
    sorted_samples = np.sort(samples, axis=1)
    order_k = sorted_samples[:, k - 1]  # k-th order stat (1-indexed)

    e_xk = float(np.mean(order_k))
    var_xk = float(np.var(order_k))

    print("  Simulation (500,000 trials):")
    print(_row("E[X_(k)]", f"{e_xk:.8f}"))
    print(_row("Var[X_(k)]", f"{var_xk:.8f}"))
    print(_row("Std[X_(k)]", f"{np.sqrt(var_xk):.8f}"))
    print()

    # Analytical for Uniform(0,1)
    if dist_name == "uniform" and params.get("a", 0) == 0 and params.get("b", 1) == 1:
        analytical_mean = k / (n + 1)
        analytical_var = k * (n - k + 1) / ((n + 1) ** 2 * (n + 2))
        print("  Analytical (Uniform(0,1)):")
        print(_row("E[X_(k)]", f"{analytical_mean:.8f}"))
        print(_row("Var[X_(k)]", f"{analytical_var:.8f}"))
        print()

    # Show all order statistics
    print("  All order statistic expectations:")
    for j in range(1, n + 1):
        e_j = float(np.mean(sorted_samples[:, j - 1]))
        marker = "  <--" if j == k else ""
        print(f"    E[X_({j})] = {e_j:.8f}{marker}")


# ---------------------------------------------------------------------------
# Main CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="probability_solver",
        description="Probability Solver — combinatorics, distributions, Bayes, simulation, order stats.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Sub-command")

    # -- combinations --
    p_comb = subparsers.add_parser("combinations", help="Compute C(n,k), P(n,k), multinomial")
    p_comb.add_argument("--n", type=int, required=True, help="Total items")
    p_comb.add_argument("--k", type=int, required=True, help="Items chosen")
    p_comb.add_argument("--groups", type=str, default=None,
                        help="JSON list for multinomial, e.g. '[3,2,1]'")

    # -- distribution --
    p_dist = subparsers.add_parser("distribution", help="Query a probability distribution")
    p_dist.add_argument("--type", type=str, required=True,
                        help="Distribution name (normal, binomial, poisson, ...)")
    p_dist.add_argument("--params", type=str, default=None,
                        help="JSON dict of distribution parameters")
    p_dist.add_argument("--query", type=str, default=None,
                        help='Probability query, e.g. "P(X > 1.96)"')

    # -- bayes --
    p_bayes = subparsers.add_parser("bayes", help="Bayes theorem calculator")
    p_bayes.add_argument("--prior", type=float, required=True, help="Prior P(A)")
    p_bayes.add_argument("--sensitivity", type=float, required=True, help="P(B|A)")
    p_bayes.add_argument("--specificity", type=float, required=True, help="P(~B|~A)")

    # -- simulate --
    p_sim = subparsers.add_parser("simulate", help="Monte Carlo simulation of classic problems")
    p_sim.add_argument("--problem", type=str, required=True,
                       help="Problem name: coupon_collector, birthday, gamblers_ruin, dice_sum, matching")
    p_sim.add_argument("--params", type=str, default=None,
                       help="JSON dict of problem parameters")
    p_sim.add_argument("--trials", type=int, default=100_000,
                       help="Number of simulation trials (default: 100000)")

    # -- order_stats --
    p_ord = subparsers.add_parser("order_stats", help="Order statistics E[X_(k)]")
    p_ord.add_argument("--distribution", type=str, required=True,
                       help="Base distribution (uniform, normal, exponential, ...)")
    p_ord.add_argument("--n", type=int, required=True, help="Sample size")
    p_ord.add_argument("--k", type=int, required=True, help="k-th order statistic (1-indexed)")
    p_ord.add_argument("--params", type=str, default=None,
                       help="JSON dict of distribution parameters")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    dispatch = {
        "combinations": cmd_combinations,
        "distribution": cmd_distribution,
        "bayes": cmd_bayes,
        "simulate": cmd_simulate,
        "order_stats": cmd_order_stats,
    }

    dispatch[args.command](args)


if __name__ == "__main__":
    main()
