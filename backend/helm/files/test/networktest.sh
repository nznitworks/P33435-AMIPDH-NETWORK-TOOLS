#!/bin/bash
# autorun.sh - Run commands based on environment variables and output to logs

set -e

echo "========================================"
echo "RHEL9 Network Troubleshooter Auto-Run"
echo "========================================"
echo "Time: $(date)"
echo "Hostname: $(hostname)"
echo "UID: $(id -u)"
echo "User: $(whoami)"
echo ""

# Function to run command safely and log output
run_cmd() {
    local description=$1
    local command=$2

    echo "----------------------------------------"
    echo "TEST: $description"
    echo "COMMAND: $command"
    echo "----------------------------------------"

    if eval "$command"; then
        echo "\u2705 SUCCESS"
    else
        echo "\u274c FAILED (exit code: $?)"
    fi
    echo ""
}

# Default target if not specified
TARGET="${TEST_TARGET:-google.com}"
PORT="${TEST_PORT:-80}"
DNS_SERVER="${DNS_SERVER:-8.8.8.8}"

echo "Configuration:"
echo "  Target: $TARGET"
echo "  Port: $PORT"
echo "  DNS Server: $DNS_SERVER"
echo ""

# DNS Tests
if [[ -n "$TEST_DNS" ]] || [[ -z "$TEST_SPECIFIC" ]]; then
    echo "========================================"
    echo "DNS TESTS"
    echo "========================================"

    run_cmd "DNS Lookup - dig" "dig +short $TARGET"
    run_cmd "DNS Lookup - nslookup" "nslookup $TARGET"
    run_cmd "DNS Lookup with specific DNS" "dig @$DNS_SERVER $TARGET"
    run_cmd "Reverse DNS" "dig -x 8.8.8.8 +short"
fi

# Connectivity Tests
if [[ -n "$TEST_CONNECTIVITY" ]] || [[ -z "$TEST_SPECIFIC" ]]; then
    echo "========================================"
    echo "CONNECTIVITY TESTS"
    echo "========================================"

    run_cmd "TCP Port Check - netcat" "nc -zv -w5 $TARGET $PORT 2>&1"
    run_cmd "TCP Port Check - /dev/tcp" "timeout 5 bash -c 'cat < /dev/null > /dev/tcp/$TARGET/$PORT' && echo 'Port $PORT is open' || echo 'Port $PORT is closed/filtered'"
    run_cmd "TCP Port Check - nmap" "nmap -p $PORT $TARGET"

    # Only try ping if NET_RAW is available
    if ping -c 1 -W 1 127.0.0.1 &>/dev/null; then
        run_cmd "ICMP Ping" "ping -c 4 -W 5 $TARGET"
    else
        echo "\u26a0\ufe0f  Ping not available (NET_RAW capability missing)"
    fi
fi

# HTTP/HTTPS Tests
if [[ -n "$TEST_HTTP" ]] || [[ -z "$TEST_SPECIFIC" ]]; then
    echo "========================================"
    echo "HTTP/HTTPS TESTS"
    echo "========================================"

    if [[ "$PORT" == "80" ]] || [[ "$PORT" == "8080" ]]; then
        run_cmd "HTTP GET Request" "curl -v -m 10 http://$TARGET:$PORT/"
        run_cmd "HTTP Headers Only" "curl -I -m 10 http://$TARGET:$PORT/"
    fi

    if [[ "$PORT" == "443" ]] || [[ "$PORT" == "8443" ]]; then
        run_cmd "HTTPS GET Request" "curl -v -m 10 https://$TARGET:$PORT/"
        run_cmd "SSL Certificate Check" "echo | openssl s_client -connect $TARGET:$PORT 2>/dev/null | openssl x509 -noout -text"
        run_cmd "SSL Certificate Dates" "echo | openssl s_client -connect $TARGET:$PORT 2>/dev/null | openssl x509 -noout -dates"
    fi
fi

# Port Scanning
if [[ -n "$TEST_PORTSCAN" ]]; then
    echo "========================================"
    echo "PORT SCANNING"
    echo "========================================"

    run_cmd "Common Ports Scan" "nmap -F $TARGET"
    run_cmd "Specific Ports" "nmap -p 80,443,8080,8443 $TARGET"
fi

# SSL/TLS Tests
if [[ -n "$TEST_SSL" ]]; then
    echo "========================================"
    echo "SSL/TLS TESTS"
    echo "========================================"

    run_cmd "SSL Handshake" "openssl s_client -connect $TARGET:443 < /dev/null"
    run_cmd "TLS 1.2" "openssl s_client -connect $TARGET:443 -tls1_2 < /dev/null"
    run_cmd "TLS 1.3" "openssl s_client -connect $TARGET:443 -tls1_3 < /dev/null"
fi

# Network Interface Info
if [[ -n "$TEST_NETINFO" ]] || [[ -z "$TEST_SPECIFIC" ]]; then
    echo "========================================"
    echo "NETWORK INFORMATION"
    echo "========================================"

    run_cmd "IP Addresses" "ip addr show"
    run_cmd "Routing Table" "ip route show"
    run_cmd "DNS Configuration" "cat /etc/resolv.conf"
    run_cmd "Network Connections" "ss -tulpn || netstat -tulpn"
fi

# Custom Command
if [[ -n "$CUSTOM_COMMAND" ]]; then
    echo "========================================"
    echo "CUSTOM COMMAND"
    echo "========================================"

    run_cmd "Custom" "$CUSTOM_COMMAND"
fi

echo "========================================"
echo "Tests Completed: $(date)"
echo "========================================"

# Keep container running if KEEP_ALIVE is set
if [[ -n "$KEEP_ALIVE" ]]; then
    echo "KEEP_ALIVE set - container will keep running"
    echo "Sleeping indefinitely..."
    sleep infinity
else
    echo "Exiting in 10 seconds..."
    sleep 10
fi
