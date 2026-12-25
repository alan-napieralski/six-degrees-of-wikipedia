#!/bin/bash

ITERATIONS=10000
PROGRAM_PATH="main.py"

# Run from the repository root, wherever this script is called from
cd "$(dirname "$0")/.." || exit 1

for i in $(seq 1 $ITERATIONS); do
    echo "=========================="
    echo "Iteration $i of $ITERATIONS"
    echo "=========================="
    
    # Execute the get_fastest_route program
    python3 $PROGRAM_PATH
    
    # Restart MongoDB service using Homebrew
    echo "Restarting MongoDB service..."
    brew services restart mongodb-community
    
    # Give MongoDB time to restart
    echo "Waiting for MongoDB to restart..."
    sleep 5
    
    echo "Done with iteration $i" 
    echo ""
done

echo "All iterations completed!"
