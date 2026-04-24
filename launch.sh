#!/usr/bin/env bash
# launch.sh

# Get absolute path to the directory this script is in
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

cd "$SCRIPT_DIR"

echo "Starting Sybrotix Voice Studio..."
python3 app.py
