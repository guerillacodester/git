#!/usr/bin/env bash
set -Eeuo pipefail

# --- helpers ---
die() { echo "❌ $*" >&2; exit 1; }
info() { echo "➡️  $*"; }
ok()   { echo "✅ $*"; }

# --- prerequisites ---
command -v python3 >/dev/null || die "python3 not found"
command -v pip >/dev/null || die "pip not found"

# --- venv ---
if [ ! -d ".venv" ]; then
  info "Creating virtual environment (.venv)…"
  python3 -m venv .venv || die "failed to create venv"
fi
# shellcheck disable=SC1091
source .venv/bin/activate

info "Upgrading pip, wheel, setuptools…"
python -m pip install --upgrade pip wheel setuptools

# --- base requirements (if present) ---
if [ -f "requirements.txt" ]; then
  info "Installing requirements.txt…"
  pip install -r requirements.txt
else
  info "requirements.txt not found — skipping."
fi

# --- packaging sanity ---
[ -f "pyproject.toml" ] || die "pyproject.toml missing (needed for editable install)"
[ -f "setup.cfg" ] || die "setup.cfg missing (needed for editable install)"

# --- editable install of the package ---
info "Editable install of project (pip install -e .)…"
pip install -e .

# --- quick self-test ---
if command -v pytest >/dev/null; then
  info "Running unit tests…"
  pytest -q || die "Unit tests failed"
  ok "Tests passed."
else
  info "pytest not installed; skipping tests."
fi

ok "Environment ready. Activate with: source .venv/bin/activate"
echo
echo "Next you can run:"
echo "  rocks0tool init \\"
echo "    --project ROCKS0-KERNEL-MVP-UI-0818 \\"
echo "    --kernel-tag 6.1.68-20-stable \\"
echo "    --git https://github.com/radxa/kernel.git"
