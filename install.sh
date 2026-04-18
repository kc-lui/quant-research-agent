#!/usr/bin/env bash
set -euo pipefail

# ============================================================
#  Quant Research Toolkit — Installer
#  Installs agents and skills into Claude Code (~/.claude/)
# ============================================================

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
CLAUDE_DIR="${HOME}/.claude"
AGENTS_DIR="${CLAUDE_DIR}/agents"
SKILLS_DIR="${CLAUDE_DIR}/skills"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

header() {
    echo ""
    echo -e "${BOLD}${CYAN}============================================================${NC}"
    echo -e "${BOLD}${CYAN}  Quant Research Toolkit — Installer${NC}"
    echo -e "${BOLD}${CYAN}============================================================${NC}"
    echo ""
}

info()    { echo -e "  ${CYAN}[INFO]${NC}  $1"; }
success() { echo -e "  ${GREEN}[OK]${NC}    $1"; }
warn()    { echo -e "  ${YELLOW}[WARN]${NC}  $1"; }
error()   { echo -e "  ${RED}[ERR]${NC}   $1"; }

# ---- Pre-flight checks ----
check_prerequisites() {
    info "Checking prerequisites..."

    if ! command -v python3 &>/dev/null; then
        error "python3 not found. Please install Python 3.8+."
        exit 1
    fi
    success "python3 found: $(python3 --version 2>&1)"

    local missing=()
    for pkg in numpy scipy sympy; do
        if ! python3 -c "import $pkg" 2>/dev/null; then
            missing+=("$pkg")
        fi
    done

    if [ ${#missing[@]} -gt 0 ]; then
        warn "Missing Python packages: ${missing[*]}"
        echo ""
        read -p "  Install missing packages now? [Y/n] " answer
        if [[ "${answer:-Y}" =~ ^[Yy]$ ]]; then
            pip3 install "${missing[@]}" || pip3 install --break-system-packages "${missing[@]}"
            success "Packages installed."
        else
            warn "Skipping package install. Some skills may not work without: ${missing[*]}"
        fi
    else
        success "All Python packages available (numpy, scipy, sympy)."
    fi

    if [ ! -d "$CLAUDE_DIR" ]; then
        error "~/.claude/ directory not found. Is Claude Code installed?"
        exit 1
    fi
    success "Claude Code directory found."
    echo ""
}

# ---- Install agents ----
install_agents() {
    info "Installing agents..."
    mkdir -p "$AGENTS_DIR"

    for agent_file in "$REPO_DIR"/agents/*.md; do
        [ -f "$agent_file" ] || continue
        local name
        name="$(basename "$agent_file")"
        if [ -f "$AGENTS_DIR/$name" ]; then
            warn "Agent already exists, overwriting: $name"
        fi
        cp "$agent_file" "$AGENTS_DIR/$name"
        success "Installed agent: $name"
    done
}

# ---- Install skills ----
install_skills() {
    info "Installing skills..."
    mkdir -p "$SKILLS_DIR"

    for skill_dir in "$REPO_DIR"/skills/*/; do
        [ -d "$skill_dir" ] || continue
        local name
        name="$(basename "$skill_dir")"
        local target="$SKILLS_DIR/$name"

        if [ -d "$target" ]; then
            warn "Skill already exists, overwriting: $name"
            rm -rf "$target"
        fi
        cp -r "$skill_dir" "$target"
        success "Installed skill: $name"
    done
}

# ---- Uninstall ----
uninstall() {
    echo ""
    info "Uninstalling Quant Research Toolkit..."
    echo ""

    # Agents
    for agent_file in "$REPO_DIR"/agents/*.md; do
        [ -f "$agent_file" ] || continue
        local name
        name="$(basename "$agent_file")"
        if [ -f "$AGENTS_DIR/$name" ]; then
            rm "$AGENTS_DIR/$name"
            success "Removed agent: $name"
        fi
    done

    # Skills
    for skill_dir in "$REPO_DIR"/skills/*/; do
        [ -d "$skill_dir" ] || continue
        local name
        name="$(basename "$skill_dir")"
        if [ -d "$SKILLS_DIR/$name" ]; then
            rm -rf "$SKILLS_DIR/$name"
            success "Removed skill: $name"
        fi
    done

    echo ""
    success "Uninstall complete."
    echo ""
}

# ---- Summary ----
print_summary() {
    echo ""
    echo -e "${BOLD}${GREEN}============================================================${NC}"
    echo -e "${BOLD}${GREEN}  Installation Complete!${NC}"
    echo -e "${BOLD}${GREEN}============================================================${NC}"
    echo ""
    echo -e "  ${BOLD}Agent installed:${NC}"
    echo "    - quant-finance-master  (use with @quant-finance-master)"
    echo ""
    echo -e "  ${BOLD}Skills installed (8):${NC}"
    echo "    - /probability-solver"
    echo "    - /monte-carlo-pricer"
    echo "    - /stochastic-simulator"
    echo "    - /linear-algebra-toolkit"
    echo "    - /numerical-methods"
    echo "    - /greeks-dashboard"
    echo "    - /dynamic-programming-solver"
    echo "    - /quant-interview-drill"
    echo ""
    echo -e "  ${BOLD}Usage:${NC}"
    echo "    In Claude Code, type ${CYAN}@quant-finance-master${NC} to invoke the agent."
    echo "    Or use any skill directly: ${CYAN}/probability-solver${NC}, ${CYAN}/greeks-dashboard${NC}, etc."
    echo ""
    echo -e "  ${BOLD}Verify:${NC}"
    echo "    cd $(basename "$REPO_DIR") && make verify"
    echo ""
}

# ---- Main ----
main() {
    header

    case "${1:-install}" in
        install)
            check_prerequisites
            install_agents
            install_skills
            print_summary
            ;;
        uninstall|remove)
            uninstall
            ;;
        --help|-h)
            echo "Usage: $0 [install|uninstall]"
            echo ""
            echo "  install     Install agents and skills to ~/.claude/ (default)"
            echo "  uninstall   Remove installed agents and skills from ~/.claude/"
            echo ""
            ;;
        *)
            error "Unknown command: $1"
            echo "Usage: $0 [install|uninstall]"
            exit 1
            ;;
    esac
}

main "$@"
