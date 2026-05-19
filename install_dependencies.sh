#!/bin/bash
# Premium macOS Virtual Mouse Dependency Installer
set -e

# ANSI escape codes for beautiful styling
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
NC='\033[0m' # No Color

echo -e "${CYAN}${BOLD}=====================================================${NC}"
echo -e "${CYAN}${BOLD}    Premium Virtual Mouse for macOS: Installer        ${NC}"
echo -e "${CYAN}${BOLD}=====================================================${NC}"

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR] Python 3 is not installed. Please install Python 3.9+ and try again.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo -e "${GREEN}[INFO] Found Python ${PYTHON_VERSION}${NC}"

# Create a virtual environment for a clean, modular setup
VENV_DIR=".venv"
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${BLUE}[INFO] Creating Python virtual environment in ${VENV_DIR}...${NC}"
    python3 -m venv "$VENV_DIR"
fi

# Activate virtual environment
echo -e "${BLUE}[INFO] Activating virtual environment...${NC}"
source "$VENV_DIR/bin/activate"

# Upgrade pip, setuptools, and wheel
echo -e "${BLUE}[INFO] Upgrading package manager tools...${NC}"
pip install --upgrade pip setuptools wheel

# Force clean reinstall of MediaPipe to fix any corrupted/partial packages
echo -e "${BLUE}[INFO] Wiping cache and force-reinstalling MediaPipe cleanly...${NC}"
pip install --force-reinstall --no-cache-dir mediapipe==0.10.14

# Install PyObjC & other requirements
echo -e "${BLUE}[INFO] Installing Python dependencies from requirements.txt...${NC}"
pip install -r requirements.txt

echo -e ""
echo -e "${GREEN}${BOLD}[SUCCESS] Dependency installation completed successfully!${NC}"
echo -e "${YELLOW}To start the application, run: ./run.sh${NC}"
echo -e "${CYAN}${BOLD}=====================================================${NC}"
