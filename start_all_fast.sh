#!/bin/bash

# Function to kill EVERY process started by this script
cleanup() {
    echo -e "\n[EXIT] Shutting down LiDAR and Python..."
    # Kill the entire process group (the minus sign is the trick)
    kill -TERM -$$ 2>/dev/null
    exit
}

# Trap Ctrl+C (SIGINT) and run the cleanup function
trap cleanup SIGINT

echo "Starting LD19 Monitoring System..."

# Run the pipeline in the background so we can 'wait' for it
# Note: Use 'serialcom' as the driver specifically requested that name
stdbuf -oL ./start_node.sh LD19 serialcom /dev/ttyUSB0 2>&1 | python3 lidar_beep_fast.py &

# Wait for the background processes to finish
wait

