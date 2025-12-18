#!/bin/bash

INTERFACE="enX0"

# 1. Get current network traffic (in bytes)
# We check the interface for 'Receive' and 'Transmit'
TRAFFIC_BEFORE=$(cat /proc/net/dev | grep "$INTERFACE" | awk '{print $2 + $10}')

# 2. Wait 60 seconds
sleep 60

# 3. Get traffic again
TRAFFIC_AFTER=$(cat /proc/net/dev | grep "$INTERFACE" | awk '{print $2 + $10}')

# 4. Calculate Difference
DIFF=$((TRAFFIC_AFTER - TRAFFIC_BEFORE))

# 5. Threshold (Satisfactory idle uses very little. Active play uses >100KB/s)
# We'll set the threshold at 50,000 bytes (50KB) over 60 seconds.
if [ "$DIFF" -lt 50000 ]; then
    echo "Inactive traffic ($DIFF bytes). Shutting down..."
    sudo shutdown -h now
else
    echo "Active traffic ($DIFF bytes). Server stays online."
fi