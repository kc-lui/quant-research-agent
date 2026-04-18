.PHONY: install uninstall deps verify clean help drill quiz

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install agent + skills to ~/.claude/ and Python deps
	@./install.sh install

uninstall: ## Remove agent + skills from ~/.claude/
	@./install.sh uninstall

deps: ## Install Python dependencies only
	pip3 install -r requirements.txt

verify: ## Run quick verification of all 8 skills
	@echo "=== 1. probability-solver ===" && \
	python3 skills/probability-solver/scripts/probability_solver.py combinations --n 10 --k 3 && \
	echo "\n=== 2. monte-carlo-pricer ===" && \
	python3 skills/monte-carlo-pricer/scripts/monte_carlo_pricer.py european --S 100 --K 100 --T 1 --r 0.05 --sigma 0.2 --option-type call --paths 10000 && \
	echo "\n=== 3. stochastic-simulator ===" && \
	python3 skills/stochastic-simulator/scripts/stochastic_sim.py brownian --T 1 --steps 100 --paths 3 && \
	echo "\n=== 4. linear-algebra-toolkit ===" && \
	python3 skills/linear-algebra-toolkit/scripts/linalg_toolkit.py eigen --matrix '[[3,1],[1,3]]' && \
	echo "\n=== 5. numerical-methods ===" && \
	python3 skills/numerical-methods/scripts/numerical_methods.py newton --expr "x**2-2" --x0 1 --tol 1e-8 && \
	echo "\n=== 6. greeks-dashboard ===" && \
	python3 skills/greeks-dashboard/scripts/greeks_dashboard.py greeks --S 100 --K 100 --T 1 --r 0.05 --sigma 0.2 --option-type call && \
	echo "\n=== 7. dynamic-programming-solver ===" && \
	python3 skills/dynamic-programming-solver/scripts/dp_solver.py dice-game --sides 6 --rolls 3 && \
	echo "\n=== 8. quant-interview-drill ===" && \
	python3 skills/quant-interview-drill/scripts/drill.py list --category brain_teasers && \
	echo "\n=== ALL 8 SKILLS VERIFIED ==="

drill: ## Start a random quant interview drill
	python3 skills/quant-interview-drill/scripts/drill.py random

quiz: ## Run a 5-question quiz
	python3 skills/quant-interview-drill/scripts/drill.py quiz --count 5

clean: ## Remove Python cache files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; true
	find . -type f -name "*.pyc" -delete 2>/dev/null; true
