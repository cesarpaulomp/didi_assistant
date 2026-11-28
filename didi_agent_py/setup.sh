#!/usr/bin/env bash
set -e

# Setup script for didi_agent_py (Raspberry Pi / Linux)
# Usage: ./setup.sh

cd "$(dirname "$0")"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

# Activate virtual environment
# shellcheck source=/dev/null
source .venv/bin/activate

# Upgrade pip tooling
python -m pip install --upgrade pip setuptools wheel

# Install project dependencies
pip install -r requirements.txt

echo ""
echo "Setup complete. Activate the environment with:"
echo "  source .venv/bin/activate"
echo "Run the agent with:"
echo "  python src/main.py"