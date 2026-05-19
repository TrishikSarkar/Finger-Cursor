#!/bin/bash
# Premium macOS Virtual Mouse Startup Script
set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

VENV_DIR=".venv"

if [ ! -d "$VENV_DIR" ]; then
    echo -e "${RED}[ERROR] Virtual environment not found. Please run ./install_dependencies.sh first.${NC}"
    exit 1
fi

# Activate virtual environment
echo -e "${BLUE}[INFO] Activating virtual environment...${NC}"
source "$VENV_DIR/bin/activate"

# Launch main application
echo -e "${GREEN}[INFO] Launching Premium macOS Virtual Mouse Application...${NC}"
./.venv/bin/python -s main.py
