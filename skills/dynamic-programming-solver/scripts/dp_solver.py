#!/usr/bin/env python3
"""Dynamic programming solver for quantitative finance problems.

Covers: gambler's ruin, dice game, World Series, binomial tree option pricing,
secretary problem, coin game, and dynamic card game.
Based on Green Book Ch.5.3.
"""

import argparse
import json
import math
import sys
from functools import lru_cache

import numpy as np


# ---------------------------------------------------------------------------
# Gambler's Ruin
# ---------------------------------------------------------------------------

def gamblers_ruin(p: float, initial: int, target: int) -> None:
    """Compute probability of reaching target before 0, and expected duration."""
    q = 1.0 - p
    n = target

    # DP arrays
    prob = [0.0] * (n + 1)
    prob[n] = 1.0
    duration = [0.0] * (n + 1)

    # Analytical formula for probability
    if abs(p - 0.5) < 1e-12:
        analytical_prob = initial / n
    else:
        r = q / p
        analytical_prob = (1.0 - r ** initial) / (1.0 - r ** n)

    # DP via solving the system iteratively (value iteration)
    for _ in range(10000):
        old_prob = prob[:]
        for k in range(1, n):
            prob[k] = p * old_prob[k + 1] + q * old_prob[k - 1]
        if max(abs(prob[k] - old_prob[k]) for k in range(1, n)) < 1e-12:
            break

    # Expected duration via DP
    for _ in range(100000):
        old_dur = duration[:]
        for k in range(1, n):
            duration[k] = 1.0 + p * old_dur[k + 1] + q * old_dur[k - 1]
        if max(abs(duration[k] - old_dur[k]) for k in range(1, n)) < 1e-10:
            break

    # Analytical expected duration
    if abs(p - 0.5) < 1e-12:
        analytical_duration = initial * (n - initial)
    else:
        r = q / p
        analytical_duration = (initial / (q - p)) - (n / (q - p)) * (1 - r ** initial) / (1 - r ** n)

    print("=" * 60)
    print("GAMBLER'S RUIN")
    print("=" * 60)
    print(f"Win probability per round (p): {p}")
    print(f"Initial wealth:               {initial}")
    print(f"Target wealth:                {target}")
    print("-" * 60)
    print(f"P(reach {target} before 0):")
    print(f"  DP result:         {prob[initial]:.10f}")
    print(f"  Analytical result: {analytical_prob:.10f}")
    print(f"Expected duration:")
    print(f"  DP result:         {duration[initial]:.4f}")
    print(f"  Analytical result: {analytical_duration:.4f}")
    print("-" * 60)
    print("Probability table (state -> P(win)):")
    for k in range(n + 1):
        print(f"  k={k:3d}:  P(win) = {prob[k]:.8f}")


# ---------------------------------------------------------------------------
# Dice Game
# ---------------------------------------------------------------------------

def dice_game(sides: int, rolls: int) -> None:
    """Optimal stopping for repeated dice rolls."""
    # V[r] = expected payoff with r rolls remaining (including current)
    # With 0 rolls remaining, you must keep what you have (but this state
    # is handled differently: you always roll at least once).
    # Actually: you roll the dice, see the value, then decide to stop or
    # continue (if rolls remain).

    # V[0] = expected value of a single die roll (must accept)
    ev_single = (sides + 1) / 2.0

    # With r rolls remaining (after this one):
    # Roll the die -> get value v. Accept v or continue with r-1 rolls remaining.
    # V[r] = E[ max(v, V[r-1]) ]
    # Threshold: accept v if v >= V[r-1], i.e., threshold = ceil(V[r-1])

    values = [0.0] * (rolls + 1)
    thresholds = [0] * (rolls + 1)

    # values[0] = must accept = E[die] (last roll, no choice)
    values[0] = ev_single
    thresholds[0] = 1  # accept anything

    for r in range(1, rolls):
        # With r additional rolls available after this one
        continuation = values[r - 1]
        # E[max(die, continuation)]
        ev = 0.0
        for v in range(1, sides + 1):
            ev += max(v, continuation)
        ev /= sides
        values[r] = ev
        thresholds[r] = math.ceil(continuation)

    # values[rolls-1] is the expected value at the start (rolls total)
    # But let's index from 1 to rolls for display clarity

    print("=" * 60)
    print("DICE GAME (Optimal Stopping)")
    print("=" * 60)
    print(f"Sides: {sides}, Total rolls available: {rolls}")
    print("-" * 60)
    print(f"{'Rolls left':<12} {'Threshold':<12} {'Expected Payoff':<18}")
    print("-" * 60)

    for r in range(rolls - 1, -1, -1):
        rolls_left = r + 1
        if r == 0:
            thr_str = "accept any"
        else:
            thr_str = f">= {thresholds[r]}"
        print(f"{rolls_left:<12} {thr_str:<12} {values[r]:<18.6f}")

    print("-" * 60)
    print(f"Optimal expected payoff: {values[rolls - 1]:.6f}")


# ---------------------------------------------------------------------------
# World Series
# ---------------------------------------------------------------------------

def world_series(p: float, wins_needed: int) -> None:
    """P(team A wins best-of-(2*wins_needed - 1)) series."""
    n = wins_needed

    @lru_cache(maxsize=None)
    def dp(a: int, b: int) -> float:
        """P(A wins | A needs a more wins, B needs b more wins)."""
        if a == 0:
            return 1.0
        if b == 0:
            return 0.0
        return p * dp(a - 1, b) + (1 - p) * dp(a, b - 1)

    print("=" * 60)
    print("WORLD SERIES")
    print("=" * 60)
    print(f"P(A wins each game): {p}")
    print(f"Wins needed:         {n}")
    print(f"Series length:       best of {2 * n - 1}")
    print("-" * 60)
    print(f"P(A wins series): {dp(n, n):.10f}")
    print()
    print("Probability table P(A wins | A needs i, B needs j):")
    print(f"{'':>6}", end="")
    for j in range(n + 1):
        print(f"{'B=' + str(j):>10}", end="")
    print()
    for i in range(n + 1):
        print(f"A={i:<3}", end="  ")
        for j in range(n + 1):
            print(f"{dp(i, j):>10.6f}", end="")
        print()


# ---------------------------------------------------------------------------
# Binomial Tree Option Pricing
# ---------------------------------------------------------------------------

def binomial_tree(S: float, K: float, T: float, r: float, sigma: float,
                  steps: int, option_type: str, exercise: str) -> None:
    """CRR binomial tree for European/American call/put."""
    dt = T / steps
    u = math.exp(sigma * math.sqrt(dt))
    d = 1.0 / u
    p_up = (math.exp(r * dt) - d) / (u - d)
    p_down = 1.0 - p_up
    disc = math.exp(-r * dt)

    is_call = option_type.lower() == "call"
    is_american = exercise.lower() == "american"

    # Terminal payoffs
    prices = np.zeros(steps + 1)
    for i in range(steps + 1):
        prices[i] = S * (u ** (steps - i)) * (d ** i)

    if is_call:
        option_values = np.maximum(prices - K, 0.0)
    else:
        option_values = np.maximum(K - prices, 0.0)

    # Backward induction
    for step in range(steps - 1, -1, -1):
        for i in range(step + 1):
            option_values[i] = disc * (p_up * option_values[i] + p_down * option_values[i + 1])
            if is_american:
                spot = S * (u ** (step - i)) * (d ** i)
                if is_call:
                    intrinsic = max(spot - K, 0.0)
                else:
                    intrinsic = max(K - spot, 0.0)
                option_values[i] = max(option_values[i], intrinsic)

    tree_price = option_values[0]

    # Black-Scholes analytical (European only)
    bs_price = None
    if exercise.lower() == "european" or True:  # always show for comparison
        from math import log, sqrt
        d1 = (log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * sqrt(T))
        d2 = d1 - sigma * sqrt(T)
        # Standard normal CDF using error function
        def norm_cdf(x):
            return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))
        if is_call:
            bs_price = S * norm_cdf(d1) - K * math.exp(-r * T) * norm_cdf(d2)
        else:
            bs_price = K * math.exp(-r * T) * norm_cdf(-d2) - S * norm_cdf(-d1)

    # European price via tree for comparison (if American)
    european_price = None
    if is_american:
        ev = np.zeros(steps + 1)
        for i in range(steps + 1):
            spot = S * (u ** (steps - i)) * (d ** i)
            if is_call:
                ev[i] = max(spot - K, 0.0)
            else:
                ev[i] = max(K - spot, 0.0)
        for step in range(steps - 1, -1, -1):
            for i in range(step + 1):
                ev[i] = disc * (p_up * ev[i] + p_down * ev[i + 1])
        european_price = ev[0]

    print("=" * 60)
    print("BINOMIAL TREE OPTION PRICING")
    print("=" * 60)
    print(f"Spot (S):     {S}")
    print(f"Strike (K):   {K}")
    print(f"Maturity (T): {T}")
    print(f"Rate (r):     {r}")
    print(f"Vol (sigma):  {sigma}")
    print(f"Steps:        {steps}")
    print(f"Type:         {option_type.upper()} / {exercise.upper()}")
    print("-" * 60)
    print(f"Tree parameters:")
    print(f"  dt = {dt:.8f}")
    print(f"  u  = {u:.8f}")
    print(f"  d  = {d:.8f}")
    print(f"  p  = {p_up:.8f}")
    print("-" * 60)
    print(f"Binomial tree price: {tree_price:.6f}")
    if bs_price is not None:
        print(f"Black-Scholes price: {bs_price:.6f} (European)")
    if is_american and european_price is not None:
        print(f"European tree price: {european_price:.6f}")
        premium = tree_price - european_price
        print(f"Early exercise premium: {premium:.6f}")


# ---------------------------------------------------------------------------
# Secretary Problem
# ---------------------------------------------------------------------------

def secretary(n: int) -> None:
    """Secretary / best-choice problem via DP."""
    # Optimal strategy: reject first k candidates, then pick first one
    # better than all previous. Find optimal k.

    # P(win | reject first k) = (k/n) * sum_{i=k+1}^{n} 1/(i-1)
    best_k = 0
    best_prob = 0.0
    all_probs = []

    for k in range(n):
        if k == 0:
            # Accept the first candidate: P(best) = 1/n
            prob = 1.0 / n
        else:
            prob = 0.0
            for i in range(k + 1, n + 1):
                # Candidate i is selected if they are the best so far,
                # and the best of first i-1 is in the first k
                prob += (k / (i - 1))
            prob /= n
        all_probs.append((k, prob))
        if prob > best_prob:
            best_prob = prob
            best_k = k

    # Theoretical: k* ~ n/e
    theoretical_k = round(n / math.e)
    theoretical_prob = 1.0 / math.e if n > 50 else best_prob

    print("=" * 60)
    print("SECRETARY PROBLEM (Best Choice)")
    print("=" * 60)
    print(f"Number of candidates: {n}")
    print("-" * 60)
    print(f"Optimal rejection count (k*): {best_k}")
    print(f"Theoretical k* ~ n/e:         {theoretical_k}")
    print(f"P(selecting the best):        {best_prob:.10f}")
    print(f"Theoretical limit (1/e):      {1.0 / math.e:.10f}")
    print("-" * 60)

    # Show top-10 values around the optimum
    start = max(0, best_k - 5)
    end = min(n, best_k + 6)
    print(f"Probabilities around optimal k:")
    print(f"{'k':<8} {'P(best)':<15}")
    for k, prob in all_probs[start:end]:
        marker = " <-- optimal" if k == best_k else ""
        print(f"{k:<8} {prob:<15.10f}{marker}")


# ---------------------------------------------------------------------------
# Coin Game
# ---------------------------------------------------------------------------

def coin_game(values: list) -> None:
    """Two players pick from ends of array, both play optimally."""
    n = len(values)
    vals = values

    @lru_cache(maxsize=None)
    def dp(i: int, j: int) -> float:
        """Max value for the current player picking from vals[i..j]."""
        if i > j:
            return 0.0
        if i == j:
            return vals[i]
        pick_left = vals[i] + min(dp(i + 2, j), dp(i + 1, j - 1))
        pick_right = vals[j] + min(dp(i + 1, j - 1), dp(i, j - 2))
        return max(pick_left, pick_right)

    # Alternative: track both players' scores
    @lru_cache(maxsize=None)
    def dp2(i: int, j: int) -> tuple:
        """(current_player_value, other_player_value) for vals[i..j]."""
        if i > j:
            return (0, 0)
        if i == j:
            return (vals[i], 0)
        # Pick left
        other_left = dp2(i + 1, j)
        val_left = vals[i] + other_left[1]
        opp_left = other_left[0]
        # Pick right
        other_right = dp2(i, j - 1)
        val_right = vals[j] + other_right[1]
        opp_right = other_right[0]
        if val_left >= val_right:
            return (val_left, opp_left)
        else:
            return (val_right, opp_right)

    first_player_val = dp(0, n - 1)
    total = sum(vals)

    # Reconstruct strategy
    moves = []
    i, j = 0, n - 1
    player = 1
    while i <= j:
        if i == j:
            moves.append((player, f"pick vals[{i}]={vals[i]}", vals[i]))
            break
        pick_left = vals[i] + min(dp(i + 2, j), dp(i + 1, j - 1))
        pick_right = vals[j] + min(dp(i + 1, j - 1), dp(i, j - 2))
        if pick_left >= pick_right:
            moves.append((player, f"pick left vals[{i}]={vals[i]}", vals[i]))
            i += 1
        else:
            moves.append((player, f"pick right vals[{j}]={vals[j]}", vals[j]))
            j -= 1
        player = 3 - player  # toggle 1<->2

    print("=" * 60)
    print("COIN GAME (Two Players Pick from Ends)")
    print("=" * 60)
    print(f"Values: {vals}")
    print(f"Total:  {total}")
    print("-" * 60)
    print(f"Player 1 optimal value: {first_player_val:.2f}")
    print(f"Player 2 optimal value: {total - first_player_val:.2f}")
    print("-" * 60)
    print("Optimal play sequence:")
    p1_total, p2_total = 0, 0
    for player, desc, val in moves:
        if player == 1:
            p1_total += val
        else:
            p2_total += val
        print(f"  Player {player}: {desc}  (P1={p1_total:.0f}, P2={p2_total:.0f})")


# ---------------------------------------------------------------------------
# Card Game
# ---------------------------------------------------------------------------

def card_game(red: int, black: int) -> None:
    """Dynamic card game: red +$1, black -$1, can stop anytime."""

    @lru_cache(maxsize=None)
    def dp(r: int, b: int) -> float:
        """Expected value with r red and b black cards remaining."""
        if r == 0:
            return 0.0  # all remaining are black, stop immediately
        if b == 0:
            return float(r)  # all remaining are red, draw them all
        total = r + b
        # Expected value of continuing
        ev_continue = (r / total) * (1.0 + dp(r - 1, b)) + (b / total) * (-1.0 + dp(r, b - 1))
        # Can stop at 0
        return max(0.0, ev_continue)

    optimal_value = dp(red, black)

    print("=" * 60)
    print("DYNAMIC CARD GAME")
    print("=" * 60)
    print(f"Red cards (each +$1):  {red}")
    print(f"Black cards (each -$1): {black}")
    print("-" * 60)
    print(f"Optimal expected value: ${optimal_value:.6f}")
    print()

    # Show partial table
    max_display = min(red, 10)
    max_display_b = min(black, 10)
    print(f"Value table V(r, b) for r=0..{max_display}, b=0..{max_display_b}:")
    print(f"{'r\\b':<6}", end="")
    for b in range(max_display_b + 1):
        print(f"{b:>8}", end="")
    print()
    print("-" * (6 + 8 * (max_display_b + 1)))
    for r in range(max_display + 1):
        print(f"{r:<6}", end="")
        for b in range(max_display_b + 1):
            print(f"{dp(r, b):>8.4f}", end="")
        print()

    # Stopping strategy: show when to stop (V = 0 means stop)
    print()
    print("Stopping boundary (stop when net gain >= threshold):")
    print("  At state (r, b), STOP if dp(r, b) = 0 (continuing has negative EV)")
    for r in range(red + 1):
        for b in range(black + 1):
            if r + b > 0 and dp(r, b) == 0.0 and r > 0:
                print(f"  Stop at (r={r}, b={b})")
                break


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Dynamic Programming Solver for Quantitative Finance",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Problem to solve")

    # Gambler's ruin
    gr = subparsers.add_parser("gamblers-ruin", help="Gambler's ruin problem")
    gr.add_argument("--p", type=float, default=0.5, help="Win probability per round")
    gr.add_argument("--initial", type=int, default=5, help="Initial wealth")
    gr.add_argument("--target", type=int, default=10, help="Target wealth")

    # Dice game
    dg = subparsers.add_parser("dice-game", help="Optimal stopping dice game")
    dg.add_argument("--sides", type=int, default=6, help="Number of sides on die")
    dg.add_argument("--rolls", type=int, default=3, help="Number of rolls available")

    # World Series
    ws = subparsers.add_parser("world-series", help="World Series probability")
    ws.add_argument("--p", type=float, default=0.6, help="P(team A wins each game)")
    ws.add_argument("--wins-needed", type=int, default=4, help="Wins needed to win series")

    # Binomial tree
    bt = subparsers.add_parser("binomial-tree", help="Binomial tree option pricing")
    bt.add_argument("--S", type=float, default=100.0, help="Spot price")
    bt.add_argument("--K", type=float, default=105.0, help="Strike price")
    bt.add_argument("--T", type=float, default=1.0, help="Time to maturity (years)")
    bt.add_argument("--r", type=float, default=0.05, help="Risk-free rate")
    bt.add_argument("--sigma", type=float, default=0.2, help="Volatility")
    bt.add_argument("--steps", type=int, default=100, help="Number of tree steps")
    bt.add_argument("--option-type", choices=["call", "put"], default="call", help="Option type")
    bt.add_argument("--exercise", choices=["european", "american"], default="european", help="Exercise style")

    # Secretary problem
    sp = subparsers.add_parser("secretary", help="Secretary / best-choice problem")
    sp.add_argument("--n", type=int, default=100, help="Number of candidates")

    # Coin game
    cg = subparsers.add_parser("coin-game", help="Two-player coin game")
    cg.add_argument("--values", type=str, required=True, help="JSON array of coin values, e.g. '[3,9,1,2]'")

    # Card game
    cd = subparsers.add_parser("card-game", help="Dynamic card game")
    cd.add_argument("--red", type=int, default=26, help="Number of red cards")
    cd.add_argument("--black", type=int, default=26, help="Number of black cards")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "gamblers-ruin":
        gamblers_ruin(args.p, args.initial, args.target)
    elif args.command == "dice-game":
        dice_game(args.sides, args.rolls)
    elif args.command == "world-series":
        world_series(args.p, args.wins_needed)
    elif args.command == "binomial-tree":
        binomial_tree(args.S, args.K, args.T, args.r, args.sigma,
                      args.steps, args.option_type, args.exercise)
    elif args.command == "secretary":
        secretary(args.n)
    elif args.command == "coin-game":
        vals = json.loads(args.values)
        # Convert to tuple for lru_cache compatibility
        coin_game(tuple(vals))
    elif args.command == "card-game":
        card_game(args.red, args.black)


if __name__ == "__main__":
    main()
