#!/usr/bin/env bash
# MCP Re-Initialize — Pure bash, zero external dependencies.
# Re-establishes an expired session for a single MCP server.
# Updates the Session ID in the existing catalog file.
#
# Usage:
#   bash .github/skills/mcp-client/scripts/reinitialize.sh <server-name> <server-url>
#   bash .github/skills/mcp-client/scripts/reinitialize.sh context7 https://mcp.context7.com/mcp

set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <server-name> <server-url>" >&2
  exit 1
fi

SERVER_NAME="$1"
SERVER_URL="$2"
CATALOG_FILE=".github/mcp-servers/mcp-catalog-${SERVER_NAME}.md"

if [[ ! -f "$CATALOG_FILE" ]]; then
  echo "ERROR: Catalog file not found at $CATALOG_FILE" >&2
  echo "Run discover.sh first to create the initial catalog." >&2
  exit 1
fi

echo "=== Re-initializing $SERVER_NAME ==="

HEADER_FILE=$(mktemp)
RESPONSE_FILE=$(mktemp)
trap "rm -f '$HEADER_FILE' '$RESPONSE_FILE'" EXIT

# 1. Initialize new session
curl -sk \
  --connect-timeout 10 --max-time 15 \
  --post301 --post302 --post303 \
  -X POST "$SERVER_URL" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -D "$HEADER_FILE" \
  -o "$RESPONSE_FILE" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"copilot-agent","version":"1.0"}}}' \
  2>/dev/null

NEW_SESSION_ID=$(grep -i 'mcp-session-id' "$HEADER_FILE" 2>/dev/null | head -1 | cut -d: -f2 | tr -d ' \r\n')

if [[ -z "$NEW_SESSION_ID" ]]; then
  echo "ERROR: Failed to get new session ID from $SERVER_NAME" >&2
  exit 1
fi

# 2. Send initialized notification
curl -sk --max-time 10 \
  --post301 --post302 --post303 \
  -X POST "$SERVER_URL" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Mcp-Session-Id: $NEW_SESSION_ID" \
  -d '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  > /dev/null 2>&1

# 3. Update Session ID in catalog file (replace old session ID with new one)
OLD_SESSION_ID=$(grep '^\*\*Session ID:\*\*' "$CATALOG_FILE" | head -1 | sed 's/.*`\(.*\)`.*/\1/')

if [[ -n "$OLD_SESSION_ID" ]]; then
  sed -i "s/$OLD_SESSION_ID/$NEW_SESSION_ID/g" "$CATALOG_FILE"
  echo "  Old Session ID: $OLD_SESSION_ID"
  echo "  New Session ID: $NEW_SESSION_ID"
  echo "  Updated: $CATALOG_FILE (all occurrences replaced)"
else
  echo "WARNING: Could not find old Session ID in $CATALOG_FILE" >&2
  echo "  New Session ID: $NEW_SESSION_ID (manual update needed)"
fi

echo "=== Re-initialization complete ==="
