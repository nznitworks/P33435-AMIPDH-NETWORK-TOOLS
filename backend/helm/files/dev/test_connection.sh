#!/bin/bash

# Network connectivity test script for ecs1v.corp.int
# This script tests various aspects of network connectivity

set -e

TARGET_HOST="alert.ing.net"
LOG_PREFIX="[$(date '+%Y-%m-%d %H:%M:%S')]"

echo "$LOG_PREFIX Starting network connectivity tests for $TARGET_HOST"
echo "========================================================"

# Function to log test results
log_result() {
    local test_name="$1"
    local result="$2"
    local details="$3"

    if [ "$result" = "PASS" ]; then
        echo "$LOG_PREFIX ✅ $test_name: PASS $details"
    else
        echo "$LOG_PREFIX ❌ $test_name: FAIL $details"
    fi
}

# Test 1: DNS Resolution
echo "$LOG_PREFIX Testing DNS resolution..."
if dig +short "$TARGET_HOST" > /dev/null 2>&1; then
    IP_ADDRESS=$(dig +short "$TARGET_HOST" | head -1)
    log_result "DNS Resolution" "PASS" "($IP_ADDRESS)"
else
    log_result "DNS Resolution" "FAIL" "(Could not resolve hostname)"
fi

# Test 2: Basic connectivity with ping (if available)
echo "$LOG_PREFIX Testing ping connectivity..."
if command -v ping > /dev/null 2>&1; then
    if ping -c 3 -W 3 "$TARGET_HOST" > /dev/null 2>&1; then
        log_result "Ping Test" "PASS" "(Host is reachable)"
    else
        log_result "Ping Test" "FAIL" "(Host unreachable or ping blocked)"
    fi
else
    log_result "Ping Test" "SKIP" "(ping command not available)"
fi




# Test 3: Port connectivity using netcat (if available)
echo "$LOG_PREFIX Testing port connectivity with netcat..."
if command -v nc > /dev/null 2>&1; then
    # Test port 9021
    if timeout 5 nc -zv "$TARGET_HOST" 9021 > /dev/null 2>&1; then
        log_result "Port 9021 (nc)" "PASS" "(Port is open)"
    else
        log_result "Port 9021 (nc)" "FAIL" "(Port closed or filtered)"
    fi
else
    log_result "Netcat Test" "SKIP" "(nc command not available)"
fi

# Test 4: TCP connectivity using bash (fallback method)
echo "$LOG_PREFIX Testing TCP connectivity with bash..."
if timeout 5 bash -c "cat < /dev/null > /dev/tcp/$TARGET_HOST/9021" 2>/dev/null; then
    log_result "TCP Port 9021 (bash)" "PASS" "(Connection successful)"
else
    log_result "TCP Port 9021 (bash)" "FAIL" "(Connection failed)"
fi



# Test 5: Trace route (if available)
echo "$LOG_PREFIX Testing network route..."
if command -v traceroute > /dev/null 2>&1; then
    echo "$LOG_PREFIX Traceroute to $TARGET_HOST:"
    traceroute -m 10 "$TARGET_HOST" 2>/dev/null | head -10 || log_result "Traceroute" "FAIL" "(Command failed)"
elif command -v tracert > /dev/null 2>&1; then
    echo "$LOG_PREFIX Tracert to $TARGET_HOST:"
    tracert -h 10 "$TARGET_HOST" 2>/dev/null | head -10 || log_result "Traceroute" "FAIL" "(Command failed)"
else
    log_result "Traceroute" "SKIP" "(traceroute command not available)"
fi


echo "========================================================"
echo "$LOG_PREFIX Network connectivity tests completed for $TARGET_HOST"
echo "$LOG_PREFIX Test finished at $(date)"
