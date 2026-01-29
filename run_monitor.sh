#!/bin/bash
set -e

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    ./setup.sh
fi

# Run the monitor
echo "Starting Monitor..."
./venv/bin/python main.py monitor start --config secure_file_monitor/config.yaml
