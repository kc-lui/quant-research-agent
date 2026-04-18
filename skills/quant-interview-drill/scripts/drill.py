#!/usr/bin/env python3
"""
Quant Interview Drill — Practice tool for quantitative finance interview preparation.
Generates random problems from a curated bank organized by Green Book chapters.
"""

import argparse
import os
import random
import sys
import textwrap

# ---------------------------------------------------------------------------
# Problem bank loading
# ---------------------------------------------------------------------------

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BANK_PATH = os.path.join(SCRIPT_DIR, "..", "references", "problem_bank.yaml")

VALID_CATEGORIES = [
    "brain_teasers",
    "calculus",
    "probability",
    "stochastic",
    "finance",
    "algorithms",
]

VALID_DIFFICULTIES = ["easy", "medium", "hard"]

CATEGORY_LABELS = {
    "brain_teasers": "Brain Teasers (Ch.2)",
    "calculus": "Calculus & Linear Algebra (Ch.3)",
    "probability": "Probability (Ch.4)",
    "stochastic": "Stochastic Processes (Ch.5)",
    "finance": "Finance (Ch.6)",
    "algorithms": "Algorithms (Ch.7)",
}

DIFFICULTY_COLORS = {
    "easy": "\033[92m",      # green
    "medium": "\033[93m",    # yellow
    "hard": "\033[91m",      # red
}
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"


def load_problems():
    """Load problem bank from YAML, falling back to embedded data if needed."""
    try:
        import yaml
        with open(BANK_PATH, "r") as f:
            problems = yaml.safe_load(f)
        if isinstance(problems, list):
            return problems
    except ImportError:
        pass
    except FileNotFoundError:
        pass
    except Exception:
        pass

    # Fallback: try loading as JSON (user may have converted)
    try:
        import json
        json_path = BANK_PATH.replace(".yaml", ".json")
        with open(json_path, "r") as f:
            return json.load(f)
    except Exception:
        pass

    # Last resort: try parsing YAML manually (basic subset)
    try:
        return _parse_yaml_basic(BANK_PATH)
    except Exception as e:
        print(f"Error: Could not load problem bank: {e}", file=sys.stderr)
        print(f"Install PyYAML: pip install pyyaml", file=sys.stderr)
        sys.exit(1)


def _parse_yaml_basic(path):
    """Minimal YAML list-of-dicts parser for the problem bank format."""
    with open(path, "r") as f:
        lines = f.readlines()

    problems = []
    current = None
    current_key = None
    multiline_buf = []
    in_list = False
    list_key = None
    list_buf = []

    def _flush_multiline():
        nonlocal multiline_buf, current_key
        if current is not None and current_key and multiline_buf:
            current[current_key] = " ".join(multiline_buf).strip()
            multiline_buf = []

    def _flush_list():
        nonlocal list_buf, list_key, in_list
        if current is not None and list_key and list_buf:
            current[list_key] = list_buf
            list_buf = []
            in_list = False
            list_key = None

    for raw_line in lines:
        line = raw_line.rstrip("\n")
        stripped = line.strip()

        # Skip empty lines and comments
        if not stripped or stripped.startswith("#"):
            continue

        # New list item (top-level)
        if line.startswith("- id:"):
            _flush_multiline()
            _flush_list()
            if current is not None:
                problems.append(current)
            current = {}
            current_key = None
            val = stripped[len("- id:"):].strip()
            current["id"] = val
            continue

        # Inside a problem entry
        if current is not None:
            # Indented key: value
            if stripped.startswith("- ") and in_list:
                # List item
                list_buf.append(stripped[2:].strip().strip("\"'"))
                continue

            # Check for key: value
            if ":" in stripped and not stripped.startswith("-"):
                _flush_multiline()
                _flush_list()
                colon_idx = stripped.index(":")
                key = stripped[:colon_idx].strip()
                val = stripped[colon_idx + 1:].strip()

                if val == ">" or val == "|":
                    current_key = key
                    multiline_buf = []
                elif val.startswith("[") and val.endswith("]"):
                    # Inline list
                    items = val[1:-1].split(",")
                    current[key] = [i.strip().strip("\"'") for i in items]
                    current_key = key
                else:
                    current[key] = val.strip("\"'")
                    current_key = key
                continue

            # Continuation of multiline
            if current_key and stripped:
                multiline_buf.append(stripped)

    _flush_multiline()
    _flush_list()
    if current is not None:
        problems.append(current)

    return problems


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def wrap_text(text, width=76, indent=2):
    """Word-wrap text with consistent indentation."""
    prefix = " " * indent
    return textwrap.fill(
        text.strip(),
        width=width,
        initial_indent=prefix,
        subsequent_indent=prefix,
    )


def box_top(width=80):
    return "+" + "-" * (width - 2) + "+"


def box_bottom(width=80):
    return "+" + "-" * (width - 2) + "+"


def box_separator(width=80):
    return "+" + "-" * (width - 2) + "+"


def box_line(text, width=80):
    text = text[:width - 4]
    return "| " + text + " " * (width - 4 - len(text)) + " |"


def display_problem(problem, show_hint=False, show_solution=False):
    """Display a problem with box-drawing formatting."""
    w = 80
    diff = problem.get("difficulty", "medium")
    diff_color = DIFFICULTY_COLORS.get(diff, "")
    concepts = problem.get("concepts", [])
    if isinstance(concepts, str):
        concepts = [c.strip() for c in concepts.split(",")]

    print()
    print(box_top(w))
    print(box_line(f"{BOLD}{problem['id']}{RESET}  {problem.get('title', 'Untitled')}", w))
    print(box_line(
        f"Category: {CATEGORY_LABELS.get(problem.get('category', ''), problem.get('category', ''))}  "
        f"|  Difficulty: {diff_color}{diff.upper()}{RESET}",
        w
    ))
    if concepts:
        print(box_line(f"Concepts: {', '.join(concepts)}", w))
    print(box_separator(w))
    print(box_line("PROBLEM", w))
    print(box_separator(w))

    # Problem text
    problem_text = problem.get("problem", "No problem text.")
    for line in wrap_text(problem_text, width=w - 6).split("\n"):
        print(box_line(line, w))

    if show_hint:
        print(box_separator(w))
        print(box_line(f"{BOLD}HINT{RESET}", w))
        print(box_separator(w))
        hint_text = problem.get("hint", "No hint available.")
        for line in wrap_text(hint_text, width=w - 6).split("\n"):
            print(box_line(line, w))

    if show_solution:
        print(box_separator(w))
        print(box_line(f"{BOLD}SOLUTION{RESET}", w))
        print(box_separator(w))
        solution_text = problem.get("solution", "No solution available.")
        for line in wrap_text(solution_text, width=w - 6).split("\n"):
            print(box_line(line, w))

    print(box_bottom(w))
    print()


def display_list(problems):
    """Display a compact list of problems."""
    if not problems:
        print("  No problems found matching the criteria.")
        return

    print()
    print(f"  {'ID':<8} {'Difficulty':<12} {'Title'}")
    print(f"  {'---':<8} {'----------':<12} {'-----'}")
    for p in problems:
        diff = p.get("difficulty", "?")
        diff_color = DIFFICULTY_COLORS.get(diff, "")
        print(f"  {p['id']:<8} {diff_color}{diff:<12}{RESET} {p.get('title', 'Untitled')}")
    print(f"\n  Total: {len(problems)} problems\n")


# ---------------------------------------------------------------------------
# Filter helpers
# ---------------------------------------------------------------------------

def filter_problems(problems, category=None, difficulty=None):
    """Filter problems by category and/or difficulty."""
    result = problems
    if category:
        result = [p for p in result if p.get("category") == category]
    if difficulty:
        result = [p for p in result if p.get("difficulty") == difficulty]
    return result


def find_by_id(problems, problem_id):
    """Find a single problem by ID (case-insensitive)."""
    pid = problem_id.upper()
    for p in problems:
        if p.get("id", "").upper() == pid:
            return p
    return None


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------

def cmd_random(args, problems):
    """Show a random problem."""
    filtered = filter_problems(problems, args.category, args.difficulty)
    if not filtered:
        print("No problems match the given filters.")
        sys.exit(1)
    problem = random.choice(filtered)
    display_problem(problem)


def cmd_show(args, problems):
    """Show a specific problem by ID."""
    problem = find_by_id(problems, args.id)
    if not problem:
        print(f"Problem '{args.id}' not found.")
        sys.exit(1)
    display_problem(problem)


def cmd_hint(args, problems):
    """Show a problem with its hint."""
    problem = find_by_id(problems, args.id)
    if not problem:
        print(f"Problem '{args.id}' not found.")
        sys.exit(1)
    display_problem(problem, show_hint=True)


def cmd_solve(args, problems):
    """Show a problem with full solution."""
    problem = find_by_id(problems, args.id)
    if not problem:
        print(f"Problem '{args.id}' not found.")
        sys.exit(1)
    display_problem(problem, show_hint=True, show_solution=True)


def cmd_list(args, problems):
    """List problems, optionally filtered."""
    filtered = filter_problems(problems, args.category, args.difficulty)
    display_list(filtered)


def cmd_quiz(args, problems):
    """Run a quiz session."""
    count = args.count or 5
    filtered = filter_problems(problems, args.category, args.difficulty)
    if not filtered:
        print("No problems match the given filters.")
        sys.exit(1)

    quiz_problems = random.sample(filtered, min(count, len(filtered)))

    print()
    print(box_top(80))
    print(box_line(f"{BOLD}QUANT INTERVIEW DRILL — Quiz Mode{RESET}", 80))
    print(box_line(f"{len(quiz_problems)} questions", 80))
    if args.category:
        print(box_line(f"Category: {CATEGORY_LABELS.get(args.category, args.category)}", 80))
    if args.difficulty:
        print(box_line(f"Difficulty: {args.difficulty}", 80))
    print(box_bottom(80))

    for i, problem in enumerate(quiz_problems, 1):
        print(f"\n{DIM}--- Question {i}/{len(quiz_problems)} ---{RESET}")
        display_problem(problem)

        if i < len(quiz_problems):
            try:
                input(f"  {DIM}Press Enter for hint, or type 'skip' to continue...{RESET} ")
            except (EOFError, KeyboardInterrupt):
                print("\n\nQuiz ended.")
                return

            display_problem(problem, show_hint=True)

            try:
                input(f"  {DIM}Press Enter for solution...{RESET} ")
            except (EOFError, KeyboardInterrupt):
                print("\n\nQuiz ended.")
                return

            display_problem(problem, show_hint=True, show_solution=True)

            if i < len(quiz_problems):
                try:
                    input(f"\n  {DIM}Press Enter for next question...{RESET} ")
                except (EOFError, KeyboardInterrupt):
                    print("\n\nQuiz ended.")
                    return
        else:
            # Last question
            try:
                input(f"  {DIM}Press Enter for hint...{RESET} ")
            except (EOFError, KeyboardInterrupt):
                print("\n\nQuiz ended.")
                return
            display_problem(problem, show_hint=True)
            try:
                input(f"  {DIM}Press Enter for solution...{RESET} ")
            except (EOFError, KeyboardInterrupt):
                print("\n\nQuiz ended.")
                return
            display_problem(problem, show_hint=True, show_solution=True)

    print(f"\n{BOLD}Quiz complete!{RESET} Reviewed {len(quiz_problems)} problems.\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        description="Quant Interview Drill — Green Book practice problems",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Categories:
              brain_teasers   Logic, symmetry, pigeon hole, induction (Ch.2)
              calculus        Derivatives, integration, ODEs, linear algebra (Ch.3)
              probability     Combinatorics, Bayes, distributions, expected value (Ch.4)
              stochastic      Markov chains, martingales, Brownian motion, Ito's lemma (Ch.5)
              finance         Options, Greeks, BSM, VaR, portfolio theory (Ch.6)
              algorithms      Sorting, searching, Monte Carlo, finite differences (Ch.7)

            Examples:
              drill.py random
              drill.py random --category probability --difficulty hard
              drill.py show --id BT-001
              drill.py hint --id PR-005
              drill.py solve --id FI-003
              drill.py list --category finance
              drill.py quiz --count 5 --category stochastic
        """),
    )

    subparsers = parser.add_subparsers(dest="command", help="Subcommand")

    # random
    p_random = subparsers.add_parser("random", help="Show a random problem")
    p_random.add_argument("--category", choices=VALID_CATEGORIES, help="Filter by category")
    p_random.add_argument("--difficulty", choices=VALID_DIFFICULTIES, help="Filter by difficulty")

    # show
    p_show = subparsers.add_parser("show", help="Show a specific problem by ID")
    p_show.add_argument("--id", required=True, help="Problem ID (e.g. BT-001)")

    # hint
    p_hint = subparsers.add_parser("hint", help="Show problem with hint")
    p_hint.add_argument("--id", required=True, help="Problem ID")

    # solve
    p_solve = subparsers.add_parser("solve", help="Show problem with full solution")
    p_solve.add_argument("--id", required=True, help="Problem ID")

    # list
    p_list = subparsers.add_parser("list", help="List problems")
    p_list.add_argument("--category", choices=VALID_CATEGORIES, help="Filter by category")
    p_list.add_argument("--difficulty", choices=VALID_DIFFICULTIES, help="Filter by difficulty")

    # quiz
    p_quiz = subparsers.add_parser("quiz", help="Quiz mode — multiple problems in sequence")
    p_quiz.add_argument("--count", type=int, default=5, help="Number of questions (default: 5)")
    p_quiz.add_argument("--category", choices=VALID_CATEGORIES, help="Filter by category")
    p_quiz.add_argument("--difficulty", choices=VALID_DIFFICULTIES, help="Filter by difficulty")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    problems = load_problems()

    dispatch = {
        "random": cmd_random,
        "show": cmd_show,
        "hint": cmd_hint,
        "solve": cmd_solve,
        "list": cmd_list,
        "quiz": cmd_quiz,
    }

    handler = dispatch.get(args.command)
    if handler:
        handler(args, problems)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
