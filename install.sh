#!/usr/bin/env bash
# claude-devkit — One-command setup for Claude Code & AI coding agents.
# Safe, idempotent, zero bloat. Installs upstream CLI essentials, merges MCP configs
# without clobbering existing settings, installs 8 high-signal skills, rules, and hooks.

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROFILE="dev"
MCP_SPEC=""
TARGET_AGENT="claude"
PROJECT_DIR=""
DRY_RUN=0
RUN_DOCTOR=0
DETECT_DIR=""
SKIP_PACKAGES=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [OPTIONS]

Profiles:
  --profile minimal   Rules + 8 skills + safety hook only (no system packages)
  --profile dev       Minimal + core CLI tools (rg, jq, fd, fzf, uv) + core MCP (default)
  --profile mcp       Merge curated MCP servers into agent config
  --profile tokens    Install token-efficient CLAUDE.md/AGENTS.md rules + safety hook
  --profile all       Dev + full MCP suite + skills for Claude Code

Options:
  --mcp SPEC          Override MCP presets (e.g. core, web, data, full, or context7,git)
  --agent AGENT       Target agent for skills/MCP: claude | cursor | codex | antigravity (default: claude)
  --project DIR       Install skills and rules scoped to a specific repository
  --detect DIR        Inspect DIR and print recommended tools + MCP config
  --skip-packages     Skip OS package manager installs (apt/brew/uv)
  --doctor            Run environment health check and exit
  --dry-run           Show every action without modifying files or installing packages
  -h, --help          Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile)       PROFILE="${2:?missing profile}"; shift 2 ;;
    --mcp)           MCP_SPEC="${2:?missing mcp spec}"; shift 2 ;;
    --agent)         TARGET_AGENT="${2:?missing agent}"; shift 2 ;;
    --project)       PROJECT_DIR="${2:?missing project dir}"; shift 2 ;;
    --detect)        DETECT_DIR="${2:?missing detect dir}"; shift 2 ;;
    --skip-packages) SKIP_PACKAGES=1; shift ;;
    --doctor)        RUN_DOCTOR=1; shift ;;
    --dry-run)       DRY_RUN=1; shift ;;
    -h|--help)       usage; exit 0 ;;
    *)               echo "Unknown option: $1" >&2; usage >&2; exit 1 ;;
  esac
done

PY_BIN="$(command -v python3 || true)"
if [[ -z "$PY_BIN" ]]; then
  echo "Error: python3 is required to run claude-devkit." >&2
  exit 1
fi

BOOT_FLAGS=()
[[ "$DRY_RUN" -eq 1 ]] && BOOT_FLAGS+=(--dry-run)
[[ -n "$PROJECT_DIR" ]] && BOOT_FLAGS+=(--project "$PROJECT_DIR")

if [[ -n "$DETECT_DIR" ]]; then
  exec "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" --detect "$DETECT_DIR"
fi

if [[ "$RUN_DOCTOR" -eq 1 ]]; then
  exec "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" --doctor
fi

run_cmd() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] $*"
  else
    "$@"
  fi
}

install_cli_tools() {
  [[ "$SKIP_PACKAGES" -eq 1 ]] && return 0

  local missing=()
  for bin in rg jq fzf; do
    command -v "$bin" >/dev/null 2>&1 || missing+=("$bin")
  done
  if ! command -v fd >/dev/null 2>&1 && ! command -v fdfind >/dev/null 2>&1; then
    missing+=(fd)
  fi

  if [[ ${#missing[@]} -gt 0 ]]; then
    echo "Installing missing CLI tools: ${missing[*]}"
    if command -v brew >/dev/null 2>&1; then
      local brew_pkgs=()
      for p in "${missing[@]}"; do
        case "$p" in
          rg) brew_pkgs+=(ripgrep) ;;
          *)  brew_pkgs+=("$p") ;;
        esac
      done
      run_cmd brew install "${brew_pkgs[@]}"
    elif command -v apt-get >/dev/null 2>&1; then
      local apt_pkgs=()
      for p in "${missing[@]}"; do
        case "$p" in
          rg) apt_pkgs+=(ripgrep) ;;
          fd) apt_pkgs+=(fd-find) ;;
          *)  apt_pkgs+=("$p") ;;
        esac
      done
      if command -v sudo >/dev/null 2>&1; then
        run_cmd sudo apt-get update -qq
        run_cmd sudo apt-get install -y -qq "${apt_pkgs[@]}"
      else
        echo "Note: sudo unavailable; install manually: apt-get install ${apt_pkgs[*]}"
      fi
    else
      echo "Note: no brew/apt detected; install manually: ${missing[*]}"
    fi
  fi

  if ! command -v uv >/dev/null 2>&1; then
    echo "Installing uv (fast Python tool runner for MCP servers)..."
    if command -v brew >/dev/null 2>&1; then
      run_cmd brew install uv
    elif command -v pipx >/dev/null 2>&1; then
      run_cmd pipx install uv
    else
      run_cmd "$PY_BIN" -m pip install --user uv
    fi
  fi
}

echo "==> claude-devkit | profile=${PROFILE} agent=${TARGET_AGENT} dry_run=${DRY_RUN}"

case "$PROFILE" in
  minimal)
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-skills "$TARGET_AGENT"
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-rules claude
    [[ "$TARGET_AGENT" == "claude" ]] && "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-hooks
    ;;
  tokens)
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-rules claude
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-rules agents
    [[ "$TARGET_AGENT" == "claude" ]] && "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-hooks
    ;;
  mcp)
    spec="${MCP_SPEC:-core}"
    mcp_target="$TARGET_AGENT"
    [[ "$mcp_target" == "codex" ]] && mcp_target="claude"
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --apply-mcp "$spec" --mcp-target "$mcp_target"
    ;;
  dev)
    install_cli_tools
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-skills "$TARGET_AGENT"
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-rules claude
    [[ "$TARGET_AGENT" == "claude" ]] && "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-hooks
    spec="${MCP_SPEC:-core}"
    mcp_target="$TARGET_AGENT"
    [[ "$mcp_target" == "codex" ]] && mcp_target="claude"
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --apply-mcp "$spec" --mcp-target "$mcp_target"
    ;;
  all)
    install_cli_tools
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-skills "$TARGET_AGENT"
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-rules claude
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-rules agents
    [[ "$TARGET_AGENT" == "claude" ]] && "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --install-hooks
    spec="${MCP_SPEC:-full}"
    mcp_target="$TARGET_AGENT"
    [[ "$mcp_target" == "codex" ]] && mcp_target="claude"
    "$PY_BIN" "$SCRIPT_DIR/bootstrap.py" "${BOOT_FLAGS[@]}" --apply-mcp "$spec" --mcp-target "$mcp_target"
    ;;
  *)
    echo "Unknown profile: $PROFILE" >&2
    usage >&2
    exit 1
    ;;
esac

echo ""
"$PY_BIN" "$SCRIPT_DIR/bootstrap.py" --doctor || true
