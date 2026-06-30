#!/bin/bash
# ================================================================
# SquareCoil ERP – One-command local dev launcher (Mac / Linux)
# ================================================================
# Usage:  bash run_local.sh
# Requirements: Python 3.10 or newer
# ================================================================
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ── 1. Check Python version ──────────────────────────────────────
PY=$(command -v python3 || command -v python || true)
if [ -z "$PY" ]; then
  echo "ERROR: Python 3 not found. Install it from https://python.org"
  exit 1
fi
PY_VER=$("$PY" -c "import sys; print(sys.version_info.major*10+sys.version_info.minor)")
if [ "$PY_VER" -lt 310 ]; then
  echo "ERROR: Python 3.10+ required. Found $($PY --version)"
  exit 1
fi
echo "✓ Python OK: $("$PY" --version)"

# ── 2. Create / reuse virtual environment ────────────────────────
VENV="$SCRIPT_DIR/.venv"
if [ ! -d "$VENV" ]; then
  echo "→ Creating virtual environment..."
  "$PY" -m venv "$VENV"
fi
# Activate
source "$VENV/bin/activate"

# ── 3. Install / update dependencies ────────────────────────────
echo "→ Installing requirements (only missing ones)..."
pip install -q -r requirements.txt

# ── 4. Copy .env if not present ─────────────────────────────────
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "→ Created .env from .env.example (using defaults – SQLite)"
fi

# ── 5. Export env vars from .env ────────────────────────────────
set -o allexport
source .env 2>/dev/null || true
set +o allexport

# ── 6. Start the server ─────────────────────────────────────────
bash start.sh
