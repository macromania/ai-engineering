#!/bin/bash

# Get the script directory and source utilities
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
source "${SCRIPT_DIR}/util.sh"

# Change to project root
cd "$PROJECT_ROOT" || { echo "Failed to change directory to project root"; exit 1; }
print_status "Changed to project root: $(pwd)"

# Check if main.py exists
if [ ! -f "src/main.py" ]; then
  echo "Error: main.py not found in src directory"
  exit 1
fi

export PYTHONPATH=/workspaces/ai-engineering

poetry run python src/main.py