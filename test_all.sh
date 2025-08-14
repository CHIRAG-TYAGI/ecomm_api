#!/bin/bash

# Ensure virtual environment is active
if [ -z "$VIRTUAL_ENV" ]; then
    if [ -d ".venv" ]; then
        source .venv/bin/activate
    else
        echo "Virtual environment not found. Creating one..."
        python -m venv .venv
        source .venv/bin/activate
        pip install -r requirements.txt
    fi
fi

# Start the server in background
python run.py &
SERVER_PID=$!

# Wait for server to start
echo "Waiting for server to start..."
sleep 5

# Run the test script
python test_api.py

# Clean up: stop the server
kill $SERVER_PID
