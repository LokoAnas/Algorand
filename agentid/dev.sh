#!/usr/bin/env bash
# dev.sh — AgentID dev environment manager
# Usage: ./dev.sh [r|k]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_DIR="$SCRIPT_DIR/.dev-pids"
LOG_DIR="$SCRIPT_DIR/.dev-logs"

# ── Colors ────────────────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m'

log()  { echo -e "${CYAN}▸${NC} $*"; }
ok()   { echo -e "${GREEN}✓${NC} $*"; }
warn() { echo -e "${YELLOW}⚠${NC}  $*"; }
err()  { echo -e "${RED}✗${NC} $*"; }
hr()   { echo -e "${DIM}────────────────────────────────────────────────────${NC}"; }

# ── Prompt if no arg ──────────────────────────────────────────────────────────
if [[ $# -eq 0 ]]; then
  echo ""
  echo -e "${BOLD}AgentID Dev Environment${NC}"
  hr
  echo -e "  ${GREEN}r${NC}  — Run all services"
  echo -e "  ${RED}k${NC}  — Kill all services"
  hr
  printf "Choice [r/k]: "
  read -r CHOICE
else
  CHOICE="$1"
fi

CHOICE="${CHOICE,,}"  # lowercase

# ─────────────────────────────────────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────────────────────────────────────
run_services() {
  echo ""
  echo -e "${BOLD}Starting AgentID services…${NC}"
  hr

  mkdir -p "$PID_DIR" "$LOG_DIR"

  cd "$SCRIPT_DIR"

  # ── 0. Bootstrap missing .env files from .env.example ──────────────────────
  declare -A ENV_PAIRS=(
    ["middleware/.env"]="middleware/.env.example"
    ["agents/seller/.env"]="agents/seller/.env.example"
    ["agents/buyer/.env"]="agents/buyer/.env.example"
  )
  ENV_WARN=0
  for TARGET in "${!ENV_PAIRS[@]}"; do
    EXAMPLE="${ENV_PAIRS[$TARGET]}"
    if [[ ! -f "$SCRIPT_DIR/$TARGET" ]]; then
      if [[ -f "$SCRIPT_DIR/$EXAMPLE" ]]; then
        cp "$SCRIPT_DIR/$EXAMPLE" "$SCRIPT_DIR/$TARGET"
        warn "Created $TARGET from $EXAMPLE — fill in real values before using"
        ENV_WARN=1
      else
        err "Missing $TARGET and no $EXAMPLE found"
        exit 1
      fi
    fi
  done
  if [[ $ENV_WARN -eq 1 ]]; then
    echo ""
    echo -e "  ${YELLOW}Some .env files were auto-created from examples.${NC}"
    echo -e "  ${YELLOW}Edit them with real keys before the demo will work end-to-end.${NC}"
    echo ""
  fi

  # ── 1. Docker Compose ───────────────────────────────────────────────────────
  log "Building & starting Docker containers (middleware:8000 · seller:8001 · buyer)…"
  if ! command -v docker &>/dev/null; then
    err "docker not found — install Docker Desktop first"
    exit 1
  fi
  if ! docker info &>/dev/null; then
    err "Docker daemon not running — open Docker Desktop and wait for it to start, then retry"
    exit 1
  fi

  docker compose up --build -d 2>&1 | while IFS= read -r line; do
    echo -e "  ${DIM}${line}${NC}"
  done
  ok "Docker Compose up (waiting for health checks)"

  # ── 2. Wait for middleware health ───────────────────────────────────────────
  log "Waiting for middleware health check (http://localhost:8000/health)…"
  RETRIES=60
  until curl -sf http://localhost:8000/health >/dev/null 2>&1; do
    RETRIES=$((RETRIES - 1))
    if [[ $RETRIES -le 0 ]]; then
      err "Middleware did not become healthy after 60s"
      err "Check logs: docker compose logs middleware"
      exit 1
    fi
    # Check if container exited (crash)
    if docker compose ps middleware 2>/dev/null | grep -q "Exit\|exited"; then
      err "Middleware container crashed on startup"
      docker compose logs --tail=30 middleware 2>/dev/null
      exit 1
    fi
    printf "."
    sleep 1
  done
  echo ""
  ok "Middleware healthy"

  # ── 3. Seller health ────────────────────────────────────────────────────────
  log "Waiting for seller agent (http://localhost:8001/health)…"
  RETRIES=40
  SELLER_OK=0
  until curl -sf http://localhost:8001/health >/dev/null 2>&1; do
    RETRIES=$((RETRIES - 1))
    if [[ $RETRIES -le 0 ]]; then
      warn "Seller not healthy after 40s — check: docker compose logs seller"
      SELLER_OK=0
      break
    fi
    printf "."
    sleep 1
    SELLER_OK=1
  done
  echo ""
  if curl -sf http://localhost:8001/health >/dev/null 2>&1; then
    ok "Seller healthy"
  else
    warn "Seller may still be starting — demo will work once it's up"
  fi

  # ── 4. Vite UI dev server ───────────────────────────────────────────────────
  if [[ ! -d "$SCRIPT_DIR/ui/node_modules" ]]; then
    warn "node_modules missing — running npm install first…"
    cd "$SCRIPT_DIR/ui"
    npm install --silent
    cd "$SCRIPT_DIR"
  fi

  log "Starting Vite UI dev server (http://localhost:5173)…"
  UI_LOG="$LOG_DIR/ui.log"
  cd "$SCRIPT_DIR/ui"
  npm run dev > "$UI_LOG" 2>&1 &
  UI_PID=$!
  echo "$UI_PID" > "$PID_DIR/ui.pid"
  cd "$SCRIPT_DIR"

  # Give Vite a moment to start or crash
  sleep 3
  if ! kill -0 "$UI_PID" 2>/dev/null; then
    err "Vite failed to start — check $UI_LOG"
    exit 1
  fi
  ok "Vite running (pid $UI_PID) — logs: $UI_LOG"

  # ── Summary ─────────────────────────────────────────────────────────────────
  hr
  echo -e "${BOLD}${GREEN}All services up${NC}"
  echo ""
  echo -e "  ${CYAN}UI${NC}         http://localhost:5173"
  echo -e "  ${CYAN}Middleware${NC}  http://localhost:8000"
  echo -e "  ${CYAN}Seller${NC}      http://localhost:8001"
  echo -e "  ${CYAN}Health${NC}      http://localhost:8000/health"
  echo -e "  ${CYAN}Bazaar${NC}      http://localhost:8000/.well-known/x402"
  echo ""
  echo -e "  ${DIM}UI log:     $UI_LOG${NC}"
  echo -e "  ${DIM}Docker:     docker compose logs -f${NC}"
  echo -e "  ${DIM}Stop:       ./dev.sh k${NC}"
  hr
}

# ─────────────────────────────────────────────────────────────────────────────
# KILL
# ─────────────────────────────────────────────────────────────────────────────
kill_services() {
  echo ""
  echo -e "${BOLD}Stopping AgentID services…${NC}"
  hr

  cd "$SCRIPT_DIR"

  # ── 1. Vite UI (by PID file) ────────────────────────────────────────────────
  UI_PID_FILE="$PID_DIR/ui.pid"
  if [[ -f "$UI_PID_FILE" ]]; then
    UI_PID=$(cat "$UI_PID_FILE")
    if kill -0 "$UI_PID" 2>/dev/null; then
      log "Killing Vite (pid $UI_PID)…"
      kill "$UI_PID" 2>/dev/null || true
      # Also kill any child processes (esbuild, etc.)
      pkill -P "$UI_PID" 2>/dev/null || true
      ok "Vite stopped"
    else
      warn "Vite pid $UI_PID already dead"
    fi
    rm -f "$UI_PID_FILE"
  else
    # Fallback: find by port 5173
    VITE_PID=$(lsof -ti tcp:5173 2>/dev/null || true)
    if [[ -n "$VITE_PID" ]]; then
      log "Killing process on port 5173 (pid $VITE_PID)…"
      kill "$VITE_PID" 2>/dev/null || true
      ok "Port 5173 freed"
    else
      warn "No Vite process found on port 5173"
    fi
  fi

  # ── 2. Docker Compose ───────────────────────────────────────────────────────
  if command -v docker &>/dev/null; then
    log "Stopping Docker containers…"
    docker compose down 2>&1 | while IFS= read -r line; do
      echo -e "  ${DIM}${line}${NC}"
    done
    ok "Docker Compose down"
  else
    warn "docker not found — skipping"
  fi

  # ── 3. Stray ports cleanup ──────────────────────────────────────────────────
  for PORT in 8000 8001; do
    PID=$(lsof -ti tcp:$PORT 2>/dev/null || true)
    if [[ -n "$PID" ]]; then
      warn "Port $PORT still occupied by pid $PID — killing"
      kill "$PID" 2>/dev/null || true
    fi
  done

  # ── Cleanup PID dir ─────────────────────────────────────────────────────────
  rm -rf "$PID_DIR"

  hr
  echo -e "${BOLD}${RED}All services stopped${NC}"
  hr
}

# ─────────────────────────────────────────────────────────────────────────────
# Dispatch
# ─────────────────────────────────────────────────────────────────────────────
case "$CHOICE" in
  r|run)   run_services ;;
  k|kill)  kill_services ;;
  *)
    err "Unknown option: '$CHOICE' — use r or k"
    exit 1
    ;;
esac
