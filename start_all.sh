#!/bin/bash

# 1. Clean up old logs so Python only sees the new one
rm -rf log/*.log
mkdir -p log

# 2. Start the LiDAR node in the background
printf "LD19\nserial\n/dev/ttyUSB0\n\n\n" | ./start_node.sh &
LIDAR_PID=$!

# 3. Handle the cleanup on Ctrl+C
trap "echo 'Shutting down...'; kill $LIDAR_PID; exit" INT

# 4. Wait for the NEW log to be generated
echo "Waiting for LiDAR to initialize..."
sleep 5

# 5. Start the Python script
python3 lidar_beep.py

# 6. Cleanup if script ends
kill $LIDAR_PID
