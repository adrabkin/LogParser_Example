#!/bin/bash
# Script to run the client Docker container
# This is a convenience wrapper around the Makefile

# Change to the script's directory
cd "$(dirname "$0")"

# Run the make target
make run LOG_SERVICE_URL="${LOG_SERVICE_URL:-http://localhost:5000}"

