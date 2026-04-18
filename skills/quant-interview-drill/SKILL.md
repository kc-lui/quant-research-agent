---
name: quant-interview-drill
description: Practice quant interview questions from the Green Book — random problem generator by category (brain teasers, probability, calculus, stochastic, finance, algorithms), difficulty levels (easy/medium/hard), hint system, solution walkthrough. Use when user wants to practice quant interview questions.
---

# Quant Interview Drill

## Overview
Practice tool for quantitative finance interview preparation. Generates random problems from a curated bank organized by Green Book chapters with hints and solutions.

## Prerequisites
- Python 3.8+

## Usage

```bash
# Random problem from any category
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py random

# Problem from specific category
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py random --category brain_teasers
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py random --category probability
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py random --category calculus
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py random --category stochastic
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py random --category finance
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py random --category algorithms

# Filter by difficulty
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py random --difficulty hard

# Show specific problem by ID
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py show --id BT-001

# Show hint for a problem
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py hint --id BT-001

# Show full solution
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py solve --id BT-001

# List all problems in a category
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py list --category probability

# Quiz mode (5 random questions)
python3 ~/.claude/skills/quant-interview-drill/scripts/drill.py quiz --count 5 --category finance
```

## Categories
- `brain_teasers` — Logic, symmetry, pigeon hole, induction (Green Book Ch.2)
- `calculus` — Derivatives, integration, ODEs, linear algebra (Ch.3)
- `probability` — Combinatorics, Bayes, distributions, expected value (Ch.4)
- `stochastic` — Markov chains, martingales, Brownian motion, Ito's lemma (Ch.5)
- `finance` — Options, Greeks, BSM, VaR, portfolio theory (Ch.6)
- `algorithms` — Sorting, searching, Monte Carlo, finite differences (Ch.7)
