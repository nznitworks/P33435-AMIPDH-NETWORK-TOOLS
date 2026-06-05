#!/bin/bash

# Network connectivity test script for ecs1p.corp.int
# OpenShift compatible - uses only tools available in RHEL9 UBI container
# No ping, telnet, traceroute, or iperf3 (not available in OpenShift restricted SCC)

set -e

TARGET_HOST="alert.ing.net"
LOG_PREFIX="[$(date '+%Y-%m-%d %H:%M:%S')]"

echo "$LOG_PREFIX Starting OpenShift-compatible network connectivity tests for $TARGET_HOST"
echo "========================================================"
echo "$LOG_PREFIX Available tools: curl, wget, nc, dig, nslookup, bash /dev/tcp, nmap"
echo "$LOG_PREFIX OpenShift restrictions: NO ping, telnet, traceroute (NET_RAW capability blocked)"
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
if command -v dig > /dev/null 2>&1; then
    if dig +short "$TARGET_HOST" > /dev/null 2>&1; then
        IP_ADDRESS=$(dig +short "$TARGET_HOST" | head -1)
        log_result "DNS Resolution (dig)" "PASS" "($IP_ADDRESS)"
    else
        log_result "DNS Resolution (dig)" "FAIL" "(Could not resolve hostname)"
    fi
else
    # Fallback to nslookup if dig not available
    if command -v nslookup > /dev/null 2>&1; then
        if nslookup "$TARGET_HOST" > /dev/null 2>&1; then
            IP_ADDRESS=$(nslookup "$TARGET_HOST" | grep -A1 "Name:" | tail -1 | awk '{print $2}')
            log_result "DNS Resolution (nslookup)" "PASS" "($IP_ADDRESS)"
        else
            log_result "DNS Resolution (nslookup)" "FAIL" "(Could not resolve hostname)"
        fi
    else
        log_result "DNS Resolution" "SKIP" "(No DNS tools available)"
    fi
fi

# Test 2: Basic connectivity using curl (OpenShift preferred method)
echo "$LOG_PREFIX Testing connectivity with curl (OpenShift preferred method)..."
if command -v curl > /dev/null 2>&1; then
    # Test HTTPS connectivity for port 443
    if timeout 5 curl -s --connect-timeout 3 --max-time 5 -k "https://$TARGET_HOST:443" > /dev/null 2>&1; then
        log_result "HTTPS Connectivity (443)" "PASS" "(HTTPS service responding)"
    else
        log_result "HTTPS Connectivity (443)" "FAIL" "(HTTPS service not responding)"
    fi
else
    log_result "Curl Test" "FAIL" "(curl command not available - required for OpenShift)"
fi

# Test 3: Alternative connectivity using wget
echo "$LOG_PREFIX Testing connectivity with wget..."
if command -v wget > /dev/null 2>&1; then
    if timeout 5 wget --spider --quiet --tries=1 --connect-timeout=3 --timeout=5 --no-check-certificate "https://$TARGET_HOST:443" 2>/dev/null; then
        log_result "Wget HTTPS (443)" "PASS" "(HTTPS port reachable)"
    else
        log_result "Wget HTTPS (443)" "FAIL" "(HTTPS port unreachable)"
    fi
else
    log_result "Wget Test" "SKIP" "(wget command not available)"
fi

# Test 4: Port connectivity using netcat (excellent for OpenShift)
echo "$LOG_PREFIX Testing port connectivity with netcat..."
if command -v nc > /dev/null 2>&1; then
    if timeout 5 nc -z -v "$TARGET_HOST" 443 2>/dev/null; then
        log_result "Netcat Port 443" "PASS" "(Port is open)"
    else
        log_result "Netcat Port 443" "FAIL" "(Port closed or filtered)"
    fi
else
    log_result "Netcat Test" "FAIL" "(nc command not available - should be included in RHEL9)"
fi

# Test 5: TCP connectivity using bash /dev/tcp (always available)
echo "$LOG_PREFIX Testing TCP connectivity with bash /dev/tcp..."
if timeout 5 bash -c "exec 3<>/dev/tcp/$TARGET_HOST/443 && echo 'Connection successful' >&3" 2>/dev/null; then
    log_result "Bash TCP 443" "PASS" "(Connection successful)"
else
    log_result "Bash TCP 443" "FAIL" "(Connection failed)"
fi

# Test 6: nmap port scan (if available and allowed in OpenShift)
echo "$LOG_PREFIX Testing with nmap (if available)..."
if command -v nmap > /dev/null 2>&1; then
    if timeout 10 nmap -sT -p 443 --connect-timeout 5000ms "$TARGET_HOST" 2>/dev/null | grep -q "443/tcp open"; then
        log_result "Nmap TCP Scan (443)" "PASS" "(Port is open)"
    else
        log_result "Nmap TCP Scan (443)" "FAIL" "(Port closed or filtered)"
    fi
else
    log_result "Nmap Test" "SKIP" "(nmap command not available)"
fi

echo "========================================================"
echo "$LOG_PREFIX OpenShift network connectivity tests completed for $TARGET_HOST"
echo "$LOG_PREFIX Target port: 443 (HTTPS)"
echo "$LOG_PREFIX Tools used: curl, wget, nc, dig, bash /dev/tcp, nmap"
echo "$LOG_PREFIX OpenShift compatible: NO ping, telnet, or traceroute used"
echo "$LOG_PREFIX Test finished at $(date)"
echo "========================================================"
