#!/bin/bash

# Default values
PRODUCT=$1
MODE=$2
PORT=$3

# If no arguments were provided (like when run manually), use these defaults:
if [ -z "$PRODUCT" ]; then PRODUCT="LD19"; fi
if [ -z "$MODE" ]; then MODE="serialcom"; fi
if [ -z "$PORT" ]; then PORT="/dev/ttyUSB0"; fi

# Execute the binary directly with the 3 required arguments
./build/ldlidar_stl_node "$PRODUCT" "$MODE" "$PORT"
